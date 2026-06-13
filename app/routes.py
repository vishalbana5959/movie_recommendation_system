from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy.exc import IntegrityError

from app import db
from app.models import Favorite, SearchHistory, User

main_bp = Blueprint("main", __name__)


def recommender():
    """Small helper so routes can access the recommender object cleanly."""
    return current_app.extensions["movie_recommender"]


def _favorite_ids():
    if not current_user.is_authenticated:
        return set()
    rows = Favorite.query.filter_by(user_id=current_user.id).all()
    return {row.movie_id for row in rows}


def _save_search(query, search_type):
    """Persist meaningful searches only for logged-in users."""
    if current_user.is_authenticated and query:
        db.session.add(SearchHistory(user_id=current_user.id, query_text=query[:200], search_type=search_type))
        db.session.commit()


@main_bp.route("/")
def index():
    stats = recommender().dataset_status()
    popular = recommender().popular_movies(limit=8)
    return render_template("index.html", stats=stats, popular=popular)


@main_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("Please fill all required fields.", "danger")
        elif len(password) < 6:
            flash("Password must contain at least 6 characters.", "danger")
        elif password != confirm_password:
            flash("Passwords do not match.", "danger")
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            try:
                db.session.commit()
                login_user(user)
                flash("Account created successfully. Welcome to MovieScout!", "success")
                return redirect(url_for("main.dashboard"))
            except IntegrityError:
                db.session.rollback()
                flash("This email is already registered. Please log in instead.", "warning")

    return render_template("auth.html", mode="register")


@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            flash("Logged in successfully.", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("main.dashboard"))
        flash("Invalid email or password.", "danger")

    return render_template("auth.html", mode="login")


@main_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    stats = recommender().dataset_status()
    genres = recommender().get_genres()
    popular = recommender().popular_movies(limit=12)
    recent_searches = (
        SearchHistory.query.filter_by(user_id=current_user.id)
        .order_by(SearchHistory.created_at.desc())
        .limit(6)
        .all()
    )
    return render_template(
        "dashboard.html",
        stats=stats,
        genres=genres,
        popular=popular,
        favorite_ids=_favorite_ids(),
        recent_searches=recent_searches,
    )


@main_bp.route("/recommend", methods=["POST"])
@login_required
def recommend():
    title = request.form.get("movie_title", "").strip()
    selected_genres = request.form.getlist("genres")
    mode = request.form.get("mode", "hybrid")

    source_movie = None
    if mode == "title" and title:
        source_movie, recommendations = recommender().recommend_by_title(title, limit=18)
        _save_search(title, "movie title")
        if source_movie is None:
            flash("No close movie title found. Try a shorter or more popular title.", "warning")
    elif mode == "genre" and selected_genres:
        recommendations = recommender().recommend_by_genres(selected_genres, limit=18)
        _save_search(", ".join(selected_genres), "genre")
    else:
        recommendations = recommender().hybrid_recommend(title=title, genres=selected_genres, limit=18)
        _save_search(title or ", ".join(selected_genres), "hybrid")

    if not recommendations:
        flash("Please enter a movie name, select at least one genre, or try another query.", "warning")

    return render_template(
        "recommendations.html",
        recommendations=recommendations,
        source_movie=source_movie,
        title_query=title,
        selected_genres=selected_genres,
        favorite_ids=_favorite_ids(),
    )


@main_bp.route("/movie/<int:movie_id>")
@login_required
def movie_details(movie_id):
    movie = recommender().get_movie(movie_id)
    if movie is None:
        flash("Movie not found in the current dataset.", "warning")
        return redirect(url_for("main.dashboard"))
    is_favorite = movie_id in _favorite_ids()
    return render_template("movie.html", movie=movie, is_favorite=is_favorite)


@main_bp.route("/favorites")
@login_required
def favorites():
    saved = Favorite.query.filter_by(user_id=current_user.id).order_by(Favorite.added_at.desc()).all()
    movies = []
    for item in saved:
        movie = recommender().get_movie(item.movie_id)
        if movie:
            movies.append(movie)
    return render_template("favorites.html", movies=movies, favorite_ids=_favorite_ids())


@main_bp.route("/favorite/<int:movie_id>", methods=["POST"])
@login_required
def toggle_favorite(movie_id):
    movie = recommender().get_movie(movie_id)
    if movie is None:
        flash("Movie not found.", "danger")
        return redirect(url_for("main.dashboard"))

    favorite = Favorite.query.filter_by(user_id=current_user.id, movie_id=movie_id).first()
    if favorite:
        db.session.delete(favorite)
        flash(f"Removed {movie['title']} from favorites.", "info")
    else:
        db.session.add(Favorite(user_id=current_user.id, movie_id=movie_id))
        flash(f"Saved {movie['title']} to favorites.", "success")
    db.session.commit()
    return redirect(request.referrer or url_for("main.dashboard"))


@main_bp.route("/api/suggestions")
@login_required
def suggestions():
    query = request.args.get("q", "")
    movies = recommender().search_titles(query, limit=8)
    return jsonify([movie["full_title"] for movie in movies])


@main_bp.app_errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404
