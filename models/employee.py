from config.db import db


class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    phone = db.Column(
        db.String(15),
        unique=True,
        nullable=False
    )

    department = db.Column(
        db.String(100),
        nullable=False
    )

    file_name = db.Column(db.String(255))

    # Store S3 object key
    file_url = db.Column(db.String(500))

    # Used for file deduplication
    file_hash = db.Column(
        db.String(64),
        unique=True,
        nullable=True
    )

    def __repr__(self):
        return f"<Employee {self.name}>"