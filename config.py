import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Central place for app settings so deployment changes stay simple."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'instance' / 'moviescout.db'}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DATA_DIR = BASE_DIR / "data"
    APP_NAME = "MovieScout"
