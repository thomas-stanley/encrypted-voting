import os
basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")  # Add backup secret key generation in case env is empty
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or \
        "sqlite:///" + os.path.join(basedir, "app.db")
    VOTING_INFO = {
        "topic": "Favourite Season",
        "options": ("Spring", "Summer", "Autumn", "Winter")
        }