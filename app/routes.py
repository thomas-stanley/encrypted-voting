from flask import render_template, flash, redirect
from app import app
from app.forms import LoginForm

@app.route("/")
@app.route("/index")
def index():
    voting_info = {"topic": "Head Boy"}
    return render_template("index.html", title="Home", voting_info=voting_info)

@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        flash(f"Voting credentials entered for id {form.login_id.data}")
        return redirect("/index")
    return render_template("login.html", title="Login", form=form)