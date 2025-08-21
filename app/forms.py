from flask_wtf import FlaskForm
from wtforms import PasswordField, SubmitField
from wtforms.validators import DataRequired

class LoginForm(FlaskForm):
    token = PasswordField("Token", validators=[DataRequired()])
    submit = SubmitField("Login")
