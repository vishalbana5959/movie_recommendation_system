from datetime import datetime
from pathlib import Path

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy

from config import Config

# Extensions are created once and connected inside create_app().
# This pattern keeps imports clean and avoids circular-import problems.
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "main.login"
login_manager.login_message_category = "warning"


def create_app():
    """Create and configure the Flask application."""
    base_dir = Path(__file__).resolve().parents[1]
    app = Flask(
        __name__,
        template_folder=str(base_dir / "templates"),
        static_folder=str(base_dir / "static"),
        instance_relative_config=True,
    )
    app.config.from_object(Config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from app.models import User
    from app.recommender import MovieRecommender
    from app.routes import main_bp

    @login_manager.user_loader
    def load_user(user_id):
        """Flask-Login uses this callback to restore a user session."""
        return User.query.get(int(user_id))

    # The recommender is loaded once when the app starts.
    # Routes reuse this object instead of rebuilding TF-IDF on every request.
    app.extensions["movie_recommender"] = MovieRecommender(app.config["DATA_DIR"])

    @app.context_processor
    def inject_globals():
        """Values available in every Jinja template."""
        return {"current_year": datetime.now().year}

    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()

    return app
