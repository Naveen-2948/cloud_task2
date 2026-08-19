from flask import Flask
from dotenv import load_dotenv
import os

from config.db import db
from routes.employee_routes import employee_bp

load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URI")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

app.register_blueprint(employee_bp)

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)