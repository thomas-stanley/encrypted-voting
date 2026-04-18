import os
from dotenv import load_dotenv
from secrets import token_hex

basedir = os.path.abspath(os.path.dirname(__file__))  # Finds the path to the base directory
load_dotenv()  # Loads the data stored in .env

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")  or \
        token_hex(32)  # Either fetches the secret key from .env or generates one
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URI") or \
        "sqlite:///" + os.path.join(basedir, "app.db")  # Either fetches the database URI from .env or generates one in the base directory 

    # Fetches necessary information about the email server from .env
    MAIL_SERVER = os.environ.get("MAIL_SERVER")
    MAIL_PORT = int(os.environ.get("MAIL_PORT"))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS")
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER")

    # Allows for dynamic activation of jobs
    SCHEDULER_API_ENABLED = True
    
    VOTE_URL = os.environ.get("VOTE_URL") or \
        "http://127.0.0.1:5000"  # Either fetches the website URL from .env or uses the default value
    RECIPIENTS = os.environ.get("RECIPIENTS").split()  # Fetches the eligible voters' email addresses from .env