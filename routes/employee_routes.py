from flask import Blueprint
from controllers.employee_controller import (
    home,
    add_employee,
    view_records,
    delete_employee
)

employee_bp = Blueprint("employee", __name__)

# Home Page
employee_bp.route("/", methods=["GET"])(home)

# Add Employee
employee_bp.route("/add", methods=["POST"])(add_employee)

# View All Employees
employee_bp.route("/records", methods=["GET"])(view_records)

# Delete Employee
employee_bp.route("/delete/<int:id>", methods=["GET"])(delete_employee)