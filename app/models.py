from datetime import datetime, timedelta
from typing import Optional
import sqlalchemy as sa
import sqlalchemy.orm as so
from werkzeug.security import check_password_hash
from flask_login import UserMixin
from app import db, login

class VoterToken(UserMixin, db.Model):
    token_hash: so.Mapped[str] = so.mapped_column(sa.String(162), primary_key=True)  # Unsure how long string should be yet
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

class VotingSession(db.Model):
    id: so.Mapped([int]) = so.mapped_column(primary_key=True)
    topic: so.Mapped([str]) = so.mapped_column(sa.String(256), index=True)
    start_time: so.Mapped([datetime]) = so.mapped_column(sa.TIMESTAMP(), index=True, default=lambda: sa.func.now())
    end_time: so.Mapped([datetime]) = so.mapped_column(sa.TIMESTAMP(), index=True, default=lambda: sa.func.now() + timedelta(hours=1))
    public_g: so.Mapped([int]) = so.mapped_column(sa.Integer())  # Public key elements
    public_n: so.Mapped([int]) = so.mapped_column(sa.Integer())
    public_theta: so.Mapped([int]) = so.mapped_column(sa.Integer())

class VoterChoice(db.Model):  # Under Voting Session
    id: so.Mapped([int]) = so.mapped_column(primary_key=True)
    receipt: so.Mapped(Optional[str]) = so.mapped_column(sa.String(256))  # Salt seems unecessary here, this will just be sha-256 of the ciphertext
    voting_session_id: so.Mapped([int]) = so.mapped_column(sa.ForeignKey(VotingSession.id), index=True)

class VotingOption(db.Model):  # Under Voting Session
    id: so.Mapped([int]) = so.mapped_column(primary_key=True)
    option: so.Mapped([str]) = so.mapped_column(sa.String(256), index=True)
    aggregate_ciphertext: so.Mapped(Optional[int]) = so.mapped_column(sa.Integer())
    aggregate_plaintext: so.Mapped(Optional[int]) = so.mapped_column(sa.Integer())
    voting_session_id: so.Mapped([int]) = so.mapped_column(sa.ForeignKey(VotingSession.id), index=True)
    
    votes = so.WriteOnlyMapped["VoterCiphertext"] = so.relationship(back_populates="vote_option")

class VoterCiphertext(db.Model):  # Under Voter Choice and Voting Option
    id: so.mapped([int]) = so.mapped_column(primary_key=True)
    ciphertext: so.mapped([int]) = so.mapped_column(sa.Integer())
    voter_choice_id: so.Mapped([int]) = so.mapped_column(sa.ForeignKey(VoterChoice.id), index=True)
    voting_option_id: so.Mapped([int]) = so.mapped_column(sa.ForeignKey(VotingOption.id), index=True)

    vote_option: so.Mapped[VotingOption] = so.relationship(back_populates="votes")

