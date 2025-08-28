from urllib.parse import urlsplit
from flask import render_template, flash, redirect, url_for, request
from flask_login import current_user, login_user, logout_user, login_required
import sqlalchemy as sa
from app import app, db
from app.forms import LoginForm, VoteForm
from app.models import VoterToken

@app.route("/")
@app.route("/index")
def index():
    voting_info = {
        "topic": "Favourite Season",
        "options": ("Spring", "Summer", "Autumn", "Winter")}
    return render_template("index.html", title="Home", voting_info=voting_info)

@app.route("/logs")
def logs():
    return render_template("logs.html", title="Logs")

@app.route("/results")
def results():
    return render_template("results.html", title="Results")

@app.route("/vote", methods=["GET", "POST"])
@login_required
def vote():
    if current_user.is_anonymous:
        flash("Please Login First")
        return redirect(url_for("login"))
    voting_info = {  # Should be globalised somehow to prevent hard-coding - see my notes
    "topic": "Favourite Season",
    "options": ("Spring", "Summer", "Autumn", "Winter")}
    form = VoteForm()
    form.vote_options.choices = voting_info["options"]
    if form.validate_on_submit():
        vote_choice = form.vote_options.data  # To be put into paillier
        current_user.set_time()  # Adds timestamp
        db.session.commit()
        flash("Vote Successfully Cast! You Can Find It In The Logs")
        return redirect(url_for("logout"))
    return render_template("vote.html", title="Vote", form=form, voting_info=voting_info)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        flash("Already Logged In")
        return redirect(url_for("vote"))
    form = LoginForm()
    if form.validate_on_submit():
        users = db.session.scalars(
            sa.select(VoterToken).where(VoterToken.spent_at.is_(None)))
        if users is not None:
            for u in users:
                if u.check_token(form.token.data):
                    login_user(u)
                    next_page = request.args.get("next")
                    if not next_page or urlsplit(next_page).netloc != "":  # Default move if there is no 'next' or if 'next' is a full url with domain name
                        next_page = url_for("vote")
                    return redirect(next_page)
        flash("Invalid Token or Token Used")
        return redirect(url_for("login"))
    return render_template("login.html", title="Login", form=form)

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("index"))