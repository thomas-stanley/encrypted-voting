import sys
from flask import Flask
from config import Config
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_mail import Mail
from flask_apscheduler import APScheduler

sys.set_int_max_str_digits(100_000)  # Increases maximum string size to allow ciphertexts to fit in the database
app = Flask(__name__)  # Initialise the flask app
app.config.from_object(Config)  # Fetch the Flask variables from config.py
db = SQLAlchemy(app)  # Initialise databaes handling
migrate = Migrate(app, db)  # Initialise the latest state of the database version control
login = LoginManager(app)  # Initialise the flask login manager
login.login_view = "login"
login.login_message = "Please log in to access this page."
login.login_message_category = "warning"
mail = Mail(app)  # Initialise the mail manager
scheduler = APScheduler()  # Initialise the job scheduler
scheduler.init_app(app)
scheduler.start()

from app import routes, models