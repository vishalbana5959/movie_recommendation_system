from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db


class User(UserMixin, db.Model):
    """Registered website user."""

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    favorites = db.relationship("Favorite", backref="user", cascade="all, delete-orphan")
    searches = db.relationship("SearchHistory", backref="user", cascade="all, delete-orphan")

    def set_password(self, password):
        """Store a secure hash instead of saving the real password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Compare typed password with the stored password hash."""
        return check_password_hash(self.password_hash, password)


class Favorite(db.Model):
    """A movie saved by a logged-in user."""

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    movie_id = db.Column(db.Integer, nullable=False)
    added_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (db.UniqueConstraint("user_id", "movie_id", name="unique_user_movie"),)


class SearchHistory(db.Model):
    """Stores recent searches to make the dashboard feel personalized."""

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    query_text = db.Column(db.String(200), nullable=False)
    search_type = db.Column(db.String(40), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
