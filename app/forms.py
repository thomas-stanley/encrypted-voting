from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, IntegerField, HiddenField, RadioField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length

class LoginForm(FlaskForm):
    token = PasswordField("Token", validators=[DataRequired(), Length(max=64)])
    submit = SubmitField("Login")

class VoteForm(FlaskForm):
    vote_options = RadioField("Your Options:", choices=[], validators=[DataRequired()])
    submit = SubmitField("Cast Vote")

class CreateVoteForm(FlaskForm):
    topic = StringField("Voting Topic", validators=[DataRequired(), Length(max=64)])
    duration = IntegerField("Duration (minutes)", validators=[DataRequired(), NumberRange(min=1, max=10_080)])  # Up to a week long
    options = StringField("Voting Options (comma-separated)", validators=[DataRequired(), Length(max=256)])
    submit = SubmitField("Start Vote")

class MerkleForm(FlaskForm):
    receipt = StringField("Receipt", validators=[DataRequired(), Length(min=64, max=64)])
    submit = SubmitField("Generate Proof")