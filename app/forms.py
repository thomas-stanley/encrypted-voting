from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, IntegerField, RadioField, SubmitField
from wtforms.validators import DataRequired, NumberRange

class LoginForm(FlaskForm):
    token = PasswordField("Token", validators=[DataRequired()])
    submit = SubmitField("Login")

class VoteForm(FlaskForm):
    vote_options = RadioField("Your Options:", choices=[], validators=[DataRequired()])
    submit = SubmitField("Cast Vote")

class CreateVoteForm(FlaskForm):
    topic = StringField("Voting Topic", validators=[DataRequired()])
    duration = IntegerField("Duration (minutes)", validators=[DataRequired(), NumberRange(min=1)])
    options = StringField("Voting Options (separate each option with a comma)", validators=[DataRequired()])
    submit = SubmitField("Start Vote")
