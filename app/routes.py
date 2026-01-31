from urllib.parse import urlsplit
from flask import render_template, flash, redirect, url_for, request, g
from flask_login import current_user, login_user, logout_user, login_required
import sqlalchemy as sa
from app import app, db
from app.forms import LoginForm, VoteForm, CreateVoteForm
from app.models import VoterToken
from app.services import get_current_info, get_voting_options, add_voter_ciphertexts, start_vote
from app.audit_log import AuditLog
from app.results_handling import Results

@app.route("/")
@app.route("/index")
def index():
    voting_info = get_current_info()
    return render_template("index.html", title="Home", voting_info=voting_info)

@app.route("/logs")
def logs():
    return render_template("logs.html", title="Logs", log_tuple=AuditLog.get_logs())

@app.route("/results")
def results():
    voting_info = get_current_info()
    return render_template("results.html", title="Results", voting_info=voting_info, results_tuple=Results.get_results())

@app.route("/create_vote", methods=["GET", "POST"])
def create_vote():
    if g.active_session:
        flash("Active vote already.", "info")
        return redirect(url_for("index"))
    form = CreateVoteForm()
    if form.validate_on_submit():
        options_data = form.options.data.split(",")
        start_vote(form.topic.data, options_data, form.duration.data)
        return redirect(url_for("index"))
    return render_template("create_vote.html", title="Create Vote", form=form)

@app.route("/vote", methods=["GET", "POST"])
@login_required
def vote():
    if current_user.is_anonymous:
        flash("Please log in first.", "info")
        return redirect(url_for("login"))
    elif not g.active_session:
        flash("No current vote.", "info")
        return redirect(url_for("logout"))
    form = VoteForm()
    form.vote_options.choices = [row.option for row in get_voting_options()]
    if form.validate_on_submit():
        current_user.set_time()  # Adds timestamp
        db.session.commit()
        AuditLog.new_entry(current_user.spent_at, "VOTE_CAST", current_user.token_hash)
        logout_user()

        vote_choice = form.vote_options.data
        receipt = add_voter_ciphertexts(vote_choice)  # Adds ciphertexts and returns receipt

        flash(f"Vote successfully cast! Your receipt is '{receipt}'. You can find the timestamp of your vote on the Logs page. Once the vote ends, you can do a Merkle proof with your receipt to verify vote inclusion on the Results page.", "success")
        return redirect(url_for("index"))
    return render_template("vote.html", title="Vote", form=form, vote_active=g.active_session)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        flash("Already logged in.", "info")
        return redirect(url_for("vote"))
    elif not g.active_session:  # Don't do login if there is no vote on.
        flash("No current vote.", "info")
        return redirect(url_for("index"))
    form = LoginForm()
    if form.validate_on_submit():
        users = db.session.scalars(
            sa.select(VoterToken).where(VoterToken.spent_at.is_(None) & (VoterToken.voting_session_id == g.active_session.id)))
        if users is not None:
            for u in users:
                if u.check_token(form.token.data):
                    login_user(u)
                    next_page = request.args.get("next")
                    if not next_page or urlsplit(next_page).netloc != "":  # Default move if there is no 'next' or if 'next' is a full url with domain name
                        next_page = url_for("vote")
                    return redirect(next_page)
        flash("Invalid token or token used.", "danger")
        return redirect(url_for("login"))
    return render_template("login.html", title="Login", form=form)

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("index"))