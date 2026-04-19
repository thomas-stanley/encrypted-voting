from urllib.parse import urlsplit
from flask import render_template, flash, redirect, url_for, request, g
from flask_login import current_user, login_user, logout_user, login_required
import sqlalchemy as sa
from app import app, db
from app.forms import LoginForm, VoteForm, CreateVoteForm, MerkleForm
from app.models import VoterToken, VoterChoice, VotingSession
from app.services import get_current_info, get_voting_options, add_voter_ciphertexts, start_vote
from app.audit_log import AuditLog
from app.merkle_tree import MerkleTree, verify_proof
from app.results_handling import Results

@app.route("/")
@app.route("/index")  # The home page, voting information displayed here
def index():
    voting_info = get_current_info()
    return render_template("index.html", title="Home", voting_info=voting_info)

@app.route("/logs")  # The logs page, information fetched from logs.jsonl and displayed here
def logs():
    return render_template("logs.html", title="Logs", log_tuple=AuditLog.get_logs())

@app.route("/results", methods=["GET", "POST"])  # The results page
def results():
    voting_info = get_current_info()
    results_tuple = Results.get_results()
    forms = {entry["vote_id"]: MerkleForm(prefix=str(entry["vote_id"])) for entry in results_tuple}  # Receipt input boxes form Merkle proof

    for vote_id, form in forms.items():
        if form.validate_on_submit():
            receipt = form.receipt.data
            leaves = db.session.scalars(
                sa.select(VoterChoice.receipt).where(VoterChoice.voting_session_id == vote_id)).all()
            root = db.session.scalars(
                sa.select(VotingSession.merkle_root).where(VotingSession.id == vote_id)).one()

            tree = MerkleTree(leaves)  # Reconstruct tree and generate proof for the given receipt
            proof = tree.get_proof(receipt)

            if proof:  # If a proof has been generated, confirm that it is valid and display to the user the outcome
                valid = verify_proof(receipt, proof, root)
                if valid: 
                    flash(f"Receipt has valid merkle proof {proof}.", "success")
                    return redirect(url_for("results"))
            flash(f"Receipt not included in Vote {vote_id}.", "danger")
            return redirect(url_for("results"))
    return render_template("results.html", title="Results", forms=forms, voting_info=voting_info, results_tuple=results_tuple)

@app.route("/create_vote", methods=["GET", "POST"])  # The create vote page, votes are started from here
def create_vote():
    if g.active_session:  # Prevent access if a vote is already active
        flash("Active vote already.", "info")
        return redirect(url_for("index"))
    form = CreateVoteForm()
    if form.validate_on_submit():  # Process the form that is used for starting the vote
        options_data = form.options.data.split(",")
        start_vote(form.topic.data, options_data, form.duration.data)
        return redirect(url_for("index"))
    return render_template("create_vote.html", title="Create Vote", form=form)

@app.route("/vote", methods=["GET", "POST"])  # The vote page, users cast their votes from here
@login_required  # Only accessible if user is flagged as logged in
def vote():
    if current_user.is_anonymous:  # Prevent access if not logged in
        flash("Please log in first.", "info")
        return redirect(url_for("login"))
    elif not g.active_session:  # Prevent access if no current vote
        flash("No current vote.", "info")
        return redirect(url_for("logout"))
    form = VoteForm()
    form.vote_options.choices = [row.option for row in get_voting_options()]
    if form.validate_on_submit():  # Process the user's vote
        current_user.set_time()  # Adds timestamp
        db.session.commit()
        AuditLog.new_entry(current_user.spent_at, "VOTE_CAST", token_hash=current_user.token_hash)  # Vote cast entry added to audit log
        logout_user()  # Automatically logout the user after voting to prevent double voting

        vote_choice = form.vote_options.data
        receipt = add_voter_ciphertexts(vote_choice)  # Adds vote ciphertexts to the database and returns receipt

        flash(f"Vote successfully cast! Your receipt is '{receipt}'. You can find the timestamp of your vote on the Logs page. Once the vote ends, you can do a Merkle proof with your receipt to verify vote inclusion on the Results page.", "success")
        return redirect(url_for("index"))
    return render_template("vote.html", title="Vote", form=form, vote_active=g.active_session)


@app.route("/login", methods=["GET", "POST"])  # The login page, users login to vote from here
def login():
    if current_user.is_authenticated:  # Automatically redirect the user to the 'Vote' page if they try to login after having already logged in
        flash("Already logged in.", "info")
        return redirect(url_for("vote"))
    elif not g.active_session:  # Prevents access if no current vote
        flash("No current vote.", "info")
        return redirect(url_for("index"))
    form = LoginForm()
    if form.validate_on_submit():  # Checks the user's input token by hashing it and comparing it to the database entry
        users = db.session.scalars(
            sa.select(VoterToken).where(VoterToken.spent_at.is_(None) & (VoterToken.voting_session_id == g.active_session.id)))
        if users is not None:
            for u in users:
                if u.check_token(form.token.data):
                    login_user(u)
                    next_page = request.args.get("next")
                    if not next_page or urlsplit(next_page).netloc != "":  # Automatically redirect user to the 'Vote' page after logging in 
                        next_page = url_for("vote")
                    return redirect(next_page)
        flash("Invalid token or token used.", "danger")
        return redirect(url_for("login"))
    return render_template("login.html", title="Login", form=form)

@app.route("/logout")  # The logout page, users can press this to logout at any time (assuming they have not cast their vote yet)
def logout():
    logout_user()  # Switches the logged in flag to false
    return redirect(url_for("index"))