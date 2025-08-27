from flask import render_template, flash, redirect, url_for
from flask_login import current_user, login_user, logout_user
from app import app, db
from app.forms import LoginForm
from app.models import VoterToken

@app.route("/")
@app.route("/index")
def index():
    voting_info = {"topic": "Head Boy"}
    return render_template("index.html", title="Home", voting_info=voting_info)

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(
            sa.select(VoterToken).where(VoterToken.token_hash == user.check_token(form.token.data)))
        if user is None:
            flash("Invalid Token")
            return redirect(url_for("login"))
        login_user(user)
        return redirect(url_for("index"))  # Will be changed to voting page when added
    return render_template("login.html", title="Login", form=form)

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("index"))