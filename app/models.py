from datetime import datetime
from hashlib import sha256
from typing import Optional
import sqlalchemy as sa
import sqlalchemy.orm as so
from werkzeug.security import check_password_hash
from flask_login import UserMixin
from app import db, login


class VotingSession(db.Model):  # Basee voting_session table, indexed by id
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    topic: so.Mapped[str] = so.mapped_column(sa.String(64), index=True)
    start_time: so.Mapped[datetime] = so.mapped_column(sa.TIMESTAMP(), index=True)
    end_time: so.Mapped[datetime] = so.mapped_column(sa.TIMESTAMP(), index=True)
    public_g: so.Mapped[str] = so.mapped_column(sa.String())  # Public key elements
    public_n: so.Mapped[str] = so.mapped_column(sa.String())
    public_theta: so.Mapped[str] = so.mapped_column(sa.String())
    merkle_root: so.Mapped[Optional[str]] = so.mapped_column(sa.String())

class VoterToken(UserMixin, db.Model):  # With voting_session foreign key, indexed by token_hash
    token_hash: so.Mapped[str] = so.mapped_column(sa.String(162), primary_key=True)
    spent_at: so.Mapped[Optional[datetime]] = so.mapped_column(sa.TIMESTAMP(), index=True)
    voting_session_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VotingSession.id), index=True)

    def __repr__(self):
        return f"<Token Hash: {self.token_hash}>"

    def get_id(self):
        return self.token_hash

    def check_token(self, token):  # Hashes an entered voting token and compares it to the table entry
        return check_password_hash(self.token_hash, token)
    
    def set_time(self):  # Fetches the current time and sets spent_at to this
        self.spent_at = datetime.now()

@login.user_loader
def load_user(token_hash):  # Used for creating a login instance after a user enters their token
    return db.session.get(VoterToken, token_hash)

class VoterChoice(db.Model):  # With voting_session foreign key, indexed by id
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    receipt: so.Mapped[Optional[str]] = so.mapped_column(sa.String(256))
    voting_session_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VotingSession.id), index=True)

    def generate_receipt(self):  # Concatenates the ciphertexts and hashes them, storing the result in receipt
        voter_ciphertexts = db.session.scalars(
            sa.select(VoterCiphertext.ciphertext).where(VoterCiphertext.voter_choice_id == self.id))
        to_hash = "".join(encrypted_vote for encrypted_vote in voter_ciphertexts)
        self.receipt = sha256(to_hash.encode()).hexdigest()                

class VotingOption(db.Model):  # With voting_session foreign key, indexed by id
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    option: so.Mapped[str] = so.mapped_column(sa.String(256), index=True)
    aggregate_ciphertext: so.Mapped[Optional[str]] = so.mapped_column(sa.String())
    aggregate_plaintext: so.Mapped[Optional[int]] = so.mapped_column(sa.Integer())
    voting_session_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VotingSession.id), index=True)

    def product_ciphertexts(self):  # Calculates the product of all ciphertexts for the voting option, storing the result in aggregate_ciphertext
        option_ciphertexts = db.session.scalars(
            sa.select(VoterCiphertext.ciphertext).where(VoterCiphertext.voting_option_id == self.id))
        ciphertext_product = 1
        for cipher in option_ciphertexts:
            ciphertext_product *= int(cipher)
        self.aggregate_ciphertext = str(ciphertext_product)

class VoteOptionShare(db.Model):  # With voting_option foreign key, indexed by id
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    share_index: so.Mapped[int] = so.mapped_column(sa.Integer())  # j value in app/paillier/threshold_paillier.py
    decryption_share: so.Mapped[str] = so.mapped_column(sa.String())
    voting_option_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VotingOption.id), index=True)

class VoterCiphertext(db.Model):  # With voter_choice AND voting_option foreign keys, indexed by id
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    ciphertext: so.Mapped[str] = so.mapped_column(sa.String())
    voter_choice_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VoterChoice.id), index=True)
    voting_option_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(VotingOption.id), index=True)

