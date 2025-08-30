from datetime import datetime
from typing import Optional
import sqlalchemy as sa
import sqlalchemy.orm as so
from werkzeug.security import check_password_hash
from flask_login import UserMixin
from app import db, login

class VoterToken(UserMixin, db.Model):
    token_hash: so.Mapped[str] = so.mapped_column(sa.String(256), primary_key=True)  # Unsure how long string should be yet
    spent_at: so.Mapped[Optional[datetime]] = so.mapped_column(sa.TIMESTAMP(), index=True)  # DateTime works with or without brackets

    def __repr__(self):
        return f"<Token Hash: {self.token_hash}>"

    def get_id(self):  # Load_user by default tries to find 'id' which doesn't exist in my schema so this is required instead
        return self.token_hash

    def check_token(self, token):
        return check_password_hash(self.token_hash, token)
    
    def set_time(self):
        self.spent_at = sa.func.now()

@login.user_loader
def load_user(token_hash):
    return db.session.get(VoterToken, token_hash)

class VotingSession(db.model):
    id: so.mapped([int]) = so.mapped_column(primary_key=True)
    topic: so.mapped([str]) = so.mapped_column(sa.String(256), index=True)
    options: so.mapped()  # Voting Options
    start_time: so.mapped()  # Timestamp of start time
    end_time: so.mapped()  # End time
    public_key: so.mapped([str]) = so.mapped_column(sa.string(2048))  # Paillier public key
    aggregate_ciphertext: so.mapped(Optional[str]) = so.mapped_column(sa.string(2048))  # Can be empty, link this to ciphertext table
    plaintext_result: so.mapped(Optional[str]) = so.mapped_column(sa.string(2048))  # Final result, empty initially, link this to plaintext table

class VoterChoice(db.model):  # All under one votingsession
    vote_ciphertext: so.mapped([str]) = so.mapped_column(sa.String(2048))  # Encrypted vote, primary key
    receipt: so.mapped([str]) = so.mapped_column(sa.String(256))  # Salt seems unecessary here, this will just be sha-256 of the ciphertext


