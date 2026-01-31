from datetime import datetime
from hashlib import sha256
from typing import Optional
import sqlalchemy as sa
import sqlalchemy.orm as so
from werkzeug.security import check_password_hash
from flask_login import UserMixin
from app import db, login


class VotingSession(db.Model):
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    topic: so.Mapped[str] = so.mapped_column(sa.String(64), index=True)
    start_time: so.Mapped[datetime] = so.mapped_column(sa.TIMESTAMP(), index=True)
    end_time: so.Mapped[datetime] = so.mapped_column(sa.TIMESTAMP(), index=True)
    public_g: so.Mapped[str] = so.mapped_column(sa.String())  # Public key elements
    public_n: so.Mapped[str] = so.mapped_column(sa.String())
    public_theta: so.Mapped[str] = so.mapped_column(sa.String())
    merkle_root: so.Mapped[Optional[str]] = so.mapped_column(sa.String())

class VoterToken(UserMixin, db.Model):  # Under Voting Session
    token_hash: so.Mapped[str] = so.mapped_column(sa.String(162), primary_key=True)  # Unsure how long string should be yet
    spent_at: so.Mapped[Optional[datetime]] = so.mapped_column(sa.TIMESTAMP(), index=True)  # DateTime works with or without brackets
    voting_session_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VotingSession.id), index=True)

    def __repr__(self):
        return f"<Token Hash: {self.token_hash}>"

    def get_id(self):  # Load_user by default tries to find 'id' which doesn't exist in my schema so this is required instead
        return self.token_hash

    def check_token(self, token):
        return check_password_hash(self.token_hash, token)
    
    def set_time(self):
        self.spent_at = datetime.now()

@login.user_loader
def load_user(token_hash):
    return db.session.get(VoterToken, token_hash)

class VoterChoice(db.Model):  # Under Voting Session
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    receipt: so.Mapped[Optional[str]] = so.mapped_column(sa.String(256))
    voting_session_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VotingSession.id), index=True)

    def generate_receipt(self):
        voter_ciphertexts = db.session.scalars(
            sa.select(VoterCiphertext.ciphertext).where(VoterCiphertext.voter_choice_id == self.id))
        to_hash = "".join(encrypted_vote for encrypted_vote in voter_ciphertexts)
        self.receipt = sha256(to_hash.encode()).hexdigest()                

class VotingOption(db.Model):  # Under Voting Session
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    option: so.Mapped[str] = so.mapped_column(sa.String(256), index=True)
    aggregate_ciphertext: so.Mapped[Optional[str]] = so.mapped_column(sa.String())
    aggregate_plaintext: so.Mapped[Optional[int]] = so.mapped_column(sa.Integer())
    voting_session_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VotingSession.id), index=True)

    def product_ciphertexts(self):
        option_ciphertexts = db.session.scalars(
            sa.select(VoterCiphertext.ciphertext).where(VoterCiphertext.voting_option_id == self.id))
        ciphertext_product = 1
        for cipher in option_ciphertexts:
            ciphertext_product *= int(cipher)
        self.aggregate_ciphertext = str(ciphertext_product)

class VoteOptionShare(db.Model):  # Under Voting Option
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    share_index: so.Mapped[int] = so.mapped_column(sa.Integer())  # j value
    decryption_share: so.Mapped[str] = so.mapped_column(sa.String())
    voting_option_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VotingOption.id), index=True)

class VoterCiphertext(db.Model):  # Under Voter Choice and Voting Option
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    ciphertext: so.Mapped[str] = so.mapped_column(sa.String())
    voter_choice_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VoterChoice.id), index=True)
    voting_option_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VotingOption.id), index=True)

