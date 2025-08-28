from flask_wtf import FlaskForm
from wtforms import PasswordField, RadioField, SubmitField
from wtforms.validators import DataRequired

class LoginForm(FlaskForm):
    token = PasswordField("Token", validators=[DataRequired()])
    submit = SubmitField("Login")

class VoteForm(FlaskForm):
    vote_options = RadioField("Your Options:", choices=[], validators=[DataRequired()])
    submit = SubmitField("Cast Vote")