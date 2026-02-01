from app import app, db, mail
from app.models import VoterToken
from app.audit_log import AuditLog
from flask_mail import Message
from secrets import token_hex
from werkzeug.security import generate_password_hash
from datetime import datetime

class TokenSending:

    def __init__(self, vote_session):
        self.vote_session = vote_session
        self.emails = app.config["RECIPIENTS"]
        self.send_tokens()

    def send_tokens(self):
        with mail.connect() as conn:
            for user_email in self.emails:
                token = token_hex(32)
                new_vote_token = VoterToken(
                    token_hash=generate_password_hash(token),
                    voting_session_id=self.vote_session.id
                )
                db.session.add(new_vote_token)
                db.session.commit()

                msg = Message(
                    subject=f"Vote for {self.vote_session.topic}",
                    body=f"Your token is: {token}\nVote at: {app.config["VOTE_URL"]}",  # Might move url from config to class attribute
                    recipients=[user_email],
                )
                conn.send(msg)
                AuditLog.new_entry(datetime.now(), "TOKEN_SENT", email=user_email.strip().lower())