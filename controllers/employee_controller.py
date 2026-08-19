import hashlib

from werkzeug.utils import secure_filename
from flask import (
    request,
    redirect,
    flash,
    render_template
)

from config.db import db
from config.s3 import s3, BUCKET_NAME
from models.employee import Employee


def home():
    return render_template("index.html")


def calculate_file_hash(file):
    sha256 = hashlib.sha256()

    while True:
        data = file.read(8192)

        if not data:
            break

        sha256.update(data)

    # Move file pointer back to beginning
    file.seek(0)

    return sha256.hexdigest()


def add_employee():

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    department = request.form.get("department", "").strip()

    file = request.files.get("file")

    # Basic validation
    if not name or not email or not phone or not department:
        flash("All fields are required!", "danger")
        return redirect("/")

    # Duplicate email check
    existing_email = Employee.query.filter_by(
        email=email
    ).first()

    if existing_email:
        flash(
            "Duplicate detected: Email already exists!",
            "danger"
        )
        return redirect("/")

    # Duplicate phone check
    existing_phone = Employee.query.filter_by(
        phone=phone
    ).first()

    if existing_phone:
        flash(
            "Duplicate detected: Phone number already exists!",
            "danger"
        )
        return redirect("/")

    file_name = None
    file_hash = None

    if file and file.filename != "":

        file_name = secure_filename(file.filename)

        # Calculate file hash
        file_hash = calculate_file_hash(file)

        # Check duplicate file
        duplicate_file = Employee.query.filter_by(
            file_hash=file_hash
        ).first()

        if duplicate_file:

            flash(
                "Duplicate file detected! This file is already stored.",
                "danger"
            )

            return redirect("/")

        # Upload only unique file
        content_type = file.content_type

    s3.upload_fileobj(
    file,
    BUCKET_NAME,
    file_name,
    ExtraArgs={
        "ContentType": content_type,
        "ContentDisposition": "inline"
    }
)

    employee = Employee(
        name=name,
        email=email,
        phone=phone,
        department=department,
        file_name=file_name,
        file_url=file_name,
        file_hash=file_hash
    )

    db.session.add(employee)
    db.session.commit()

    flash(
        "Verified unique record saved successfully!",
        "success"
    )

    return redirect("/records")


def view_records():

    employees = Employee.query.all()

    for employee in employees:

        employee.view_url = None

        if employee.file_name:

            # Detect file type
            extension = employee.file_name.lower().split(".")[-1]

            if extension == "pdf":
                content_type = "application/pdf"

            elif extension in ["jpg", "jpeg"]:
                content_type = "image/jpeg"

            elif extension == "png":
                content_type = "image/png"

            else:
                content_type = "application/octet-stream"

            employee.view_url = s3.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": BUCKET_NAME,
                    "Key": employee.file_name,
                    "ResponseContentDisposition": "inline",
                    "ResponseContentType": content_type
                },
                ExpiresIn=3600
            )

    return render_template(
        "records.html",
        employees=employees
    )
def delete_employee(id):

    employee = Employee.query.get_or_404(id)

    if employee.file_name:

        try:

            s3.delete_object(
                Bucket=BUCKET_NAME,
                Key=employee.file_name
            )

        except Exception as error:
            print("S3 delete error:", error)

    db.session.delete(employee)
    db.session.commit()

    flash(
        "Employee and associated file deleted successfully!",
        "success"
    )

    return redirect("/records")