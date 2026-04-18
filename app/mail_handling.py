from app import app, db, mail
from app.models import VoterToken
from app.audit_log import AuditLog
from flask_mail import Message
from secrets import token_hex
from werkzeug.security import generate_password_hash
from datetime import datetime

class TokenSending:

    def __init__(self, vote_session):  # Fetch the current voting session and voter emails, then send the tokens.
        self.vote_session = vote_session
        self.emails = app.config["RECIPIENTS"]
        self.send_tokens()

    def send_tokens(self):
        with mail.connect() as conn:  # Establish a connection with the email server
            for user_email in self.emails:
                token = token_hex(32)
                new_vote_token = VoterToken(
                    token_hash=generate_password_hash(token),
                    voting_session_id=self.vote_session.id
                )
                db.session.add(new_vote_token)
                db.session.commit()  # Generate a new voting token and commit it to the database

                msg = Message(
                    subject=f"Vote for {self.vote_session.topic}",
                    body=f"Your token is: {token}\nVote at: {app.config["VOTE_URL"]}",
                    recipients=[user_email],
                )
                conn.send(msg)  # Create a message with the voting token and send it
                AuditLog.new_entry(datetime.now(), "TOKEN_SENT", email=user_email.strip().lower())  # Add a token sent entry to the audit log