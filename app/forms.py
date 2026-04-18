from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, IntegerField, RadioField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length

class LoginForm(FlaskForm):  # Form for the 'Login' page, with a length-restricted token entry field and a submit field
    token = PasswordField("Token", validators=[DataRequired(), Length(max=64)])
    submit = SubmitField("Login")

class VoteForm(FlaskForm):  # Form for the 'Vote' page, with a dynamic number of voting options (as a radio field) and a submit field
    vote_options = RadioField("Your Options:", choices=[], validators=[DataRequired()])
    submit = SubmitField("Cast Vote")

class CreateVoteForm(FlaskForm):  # Form for the 'Create Vote' page, with inputs for the vote topic, duration, and options (all length-restricted) and a submit field
    topic = StringField("Voting Topic", validators=[DataRequired(), Length(max=64)])
    duration = IntegerField("Duration (minutes)", validators=[DataRequired(), NumberRange(min=1, max=10_080)])  # Up to a week long
    options = StringField("Voting Options (comma-separated)", validators=[DataRequired(), Length(max=256)])
    submit = SubmitField("Start Vote")

class MerkleForm(FlaskForm):  # Form for the Merkle proof on the 'Results' page, with a fixed-length receipt entry field and a submit field
    receipt = StringField("Receipt", validators=[DataRequired(), Length(min=64, max=64)])
    submit = SubmitField("Generate Proof")