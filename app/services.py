from datetime import datetime
from flask import g
import sqlalchemy as sa
from app import app, db
from app.models import VotingSession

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