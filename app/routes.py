from flask import render_template
from app import app

@app.route("/")
@app.route("/index")
def index():
    voting_info = {"topic": "Head Boy"}
    return render_template("index.html", title="Home", voting_info=voting_info)