from datetime import datetime
from flask import g
import sqlalchemy as sa
from app import app, db
from app.models import VotingSession, VotingOption, VoterChoice, VoterCiphertext
from app.encryption import encrypt

@app.before_request
def get_current_session():
    if "active_session" not in g:
        latest_active_session = db.session.scalar(
            sa.select(VotingSession).where(datetime.now() < VotingSession.end_time))
        if latest_active_session is not None:
            g.active_session = latest_active_session
        else:
            g.active_session = None
    elif g.active_session is not None:
        if datetime.now() > g.active_session.end_time:
            g.active_session = None

def get_current_topic():
    current_vote = g.active_session
    if current_vote is not None:
        return current_vote.topic
    return None

def get_voting_options():
    voting_session = g.active_session
    voting_options = db.session.scalars(
        sa.select(VotingOption).where(VotingOption.voting_session_id == voting_session.id))
    return voting_options    

def add_voter_ciphertexts(vote_choice):
    vote_cast = VoterChoice(voting_session_id=g.active_session.id)  # Creates Voter Choice row
    db.session.add(vote_cast)
    db.session.flush()

    voting_options = get_voting_options()

    for vote_option in voting_options:
        vote_polarity = 1 if vote_choice == vote_option.option else 0
        ciphertext = encrypt(vote_polarity)
        option_ciphertext = VoterCiphertext(ciphertext=str(ciphertext),
                                            voter_choice_id=vote_cast.id,
                                            voting_option_id=vote_option.id)
        db.session.add(option_ciphertext)
    db.session.flush()

    vote_cast.generate_receipt()
    
    db.session.commit()