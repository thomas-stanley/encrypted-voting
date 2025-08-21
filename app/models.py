from datetime import datetime
from typing import Optional
import sqlalchemy as sa
import sqlalchemy.orm as so
from app import db

class VoterToken(db.Model):
    token_hash: so.Mapped[str] = so.mapped_column(sa.String(256), primary_key=True)  # Unsure how long string should be yet
    spent_at: so.Mapped[Optional[datetime]] = so.mapped_column(sa.DateTime(), index=True)  # DateTime works with or without brackets

    def __repr__(self):
        return f"<Token Hash: {self.token_hash}>"