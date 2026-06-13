import re
from difflib import get_close_matches
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class MovieRecommender:
    """Content-based movie recommender built on title, genres, tags, and popularity.

    The model uses TF-IDF to convert movie metadata into vectors. Similar movies
    are found with cosine similarity, while average rating and rating count add a
    small popularity signal so results feel practical instead of purely textual.
    """

    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.dataset_name = ""
        self.movies = pd.DataFrame()
        self.tfidf_matrix = None
        self.vectorizer = None
        self._load_and_prepare_data()

    def _dataset_paths(self):
        """Prefer the real MovieLens files when available, otherwise use seed data."""
        movielens_dir = self.data_dir / "ml-latest-small"
        if (movielens_dir / "movies.csv").exists():
            self.dataset_name = "MovieLens Latest Small"
            return {
                "movies": movielens_dir / "movies.csv",
                "ratings": movielens_dir / "ratings.csv",
                "tags": movielens_dir / "tags.csv",
            }

        self.dataset_name = "Built-in Sample Dataset"
        return {
            "movies": self.data_dir / "sample_movies.csv",
            "ratings": self.data_dir / "sample_ratings.csv",
            "tags": self.data_dir / "sample_tags.csv",
        }

    @staticmethod
    def _extract_year(title):
        match = re.search(r"\((\d{4})\)$", str(title))
        return match.group(1) if match else "Unknown"

    @staticmethod
    def _clean_title(title):
        # Remove the final release-year pattern, for example: Toy Story (1995).
        return re.sub(r"\s*\(\d{4}\)$", "", str(title)).strip()

    @staticmethod
    def _normalize(text):
        return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()

    @staticmethod
    def _weighted_rating(avg_rating, rating_count, global_avg, min_votes):
        """IMDb-style weighted score to avoid overrating movies with very few votes."""
        if rating_count <= 0:
            return global_avg
        return ((rating_count / (rating_count + min_votes)) * avg_rating) + (
            (min_votes / (rating_count + min_votes)) * global_avg
        )

    def _load_and_prepare_data(self):
        paths = self._dataset_paths()
        movies = pd.read_csv(paths["movies"])

        # Ratings and tags improve recommendation quality, but the app still works
        # if these files are missing from a custom dataset.
        ratings = pd.read_csv(paths["ratings"]) if paths["ratings"].exists() else pd.DataFrame()
        tags = pd.read_csv(paths["tags"]) if paths["tags"].exists() else pd.DataFrame()

        movies["year"] = movies["title"].apply(self._extract_year)
        movies["clean_title"] = movies["title"].apply(self._clean_title)
        movies["genres"] = movies["genres"].fillna("Unknown")
        movies["genre_text"] = movies["genres"].str.replace("|", " ", regex=False)

        if not tags.empty and {"movieId", "tag"}.issubset(tags.columns):
            tag_text = (
                tags.dropna(subset=["tag"])
                .groupby("movieId")["tag"]
                .apply(lambda values: " ".join(sorted(set(map(str, values)))))
                .reset_index(name="tag_text")
            )
            movies = movies.merge(tag_text, on="movieId", how="left")
        else:
            movies["tag_text"] = ""

        if not ratings.empty and {"movieId", "rating"}.issubset(ratings.columns):
            stats = (
                ratings.groupby("movieId")["rating"]
                .agg(avg_rating="mean", rating_count="count")
                .reset_index()
            )
            movies = movies.merge(stats, on="movieId", how="left")
        else:
            movies["avg_rating"] = 3.5
            movies["rating_count"] = 0

        movies["tag_text"] = movies["tag_text"].fillna("")
        movies["avg_rating"] = movies["avg_rating"].fillna(movies["avg_rating"].mean()).round(2)
        movies["rating_count"] = movies["rating_count"].fillna(0).astype(int)

        global_avg = movies["avg_rating"].mean() if not movies.empty else 3.5
        min_votes = max(10, int(movies["rating_count"].quantile(0.70))) if not movies.empty else 10
        movies["weighted_score"] = movies.apply(
            lambda row: self._weighted_rating(
                row["avg_rating"], row["rating_count"], global_avg, min_votes
            ),
            axis=1,
        )

        # TF-IDF works better when metadata is joined into one clean text column.
        movies["model_text"] = (
            movies["clean_title"].fillna("")
            + " "
            + movies["genre_text"].fillna("")
            + " "
            + movies["tag_text"].fillna("")
        )

        self.movies = movies.sort_values("weighted_score", ascending=False).reset_index(drop=True)
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=8000)
        self.tfidf_matrix = self.vectorizer.fit_transform(self.movies["model_text"])

    def reload(self):
        """Reload data without restarting the whole Flask app."""
        self._load_and_prepare_data()

    def dataset_status(self):
        return {
            "name": self.dataset_name,
            "movie_count": int(len(self.movies)),
            "genre_count": len(self.get_genres()),
        }

    def get_genres(self):
        genres = set()
        for value in self.movies["genres"].dropna():
            for genre in str(value).split("|"):
                if genre and genre != "(no genres listed)":
                    genres.add(genre)
        return sorted(genres)

    def get_movie(self, movie_id):
        match = self.movies[self.movies["movieId"] == int(movie_id)]
        if match.empty:
            return None
        return self._row_to_movie(match.iloc[0])

    def search_titles(self, query, limit=10):
        query_norm = self._normalize(query)
        if not query_norm:
            return []

        matches = self.movies[
            self.movies["clean_title"].str.lower().str.contains(query_norm, regex=False, na=False)
        ].head(limit)
        return [self._row_to_movie(row) for _, row in matches.iterrows()]

    def popular_movies(self, limit=12):
        top = self.movies.sort_values(["weighted_score", "rating_count"], ascending=False).head(limit)
        return [self._row_to_movie(row) for _, row in top.iterrows()]

    def recommend_by_title(self, title, limit=12):
        index = self._find_best_title_index(title)
        if index is None:
            return None, []

        similarity = cosine_similarity(self.tfidf_matrix[index], self.tfidf_matrix).flatten()
        score = (0.78 * similarity) + (0.22 * self._normalized_popularity())
        score[index] = -1  # Do not recommend the same movie as the first result.

        ranked_indices = np.argsort(score)[::-1][:limit]
        source_movie = self._row_to_movie(self.movies.iloc[index])
        recommendations = [self._row_to_movie(self.movies.iloc[i], round(float(score[i]), 4)) for i in ranked_indices]
        return source_movie, recommendations

    def recommend_by_genres(self, selected_genres, limit=18):
        selected = {genre.strip() for genre in selected_genres if genre.strip()}
        if not selected:
            return []

        scored_rows = []
        for _, row in self.movies.iterrows():
            movie_genres = set(str(row["genres"]).split("|"))
            overlap = len(selected.intersection(movie_genres))
            if overlap == 0:
                continue
            genre_score = overlap / len(selected)
            final_score = (0.72 * genre_score) + (0.28 * self._scale_rating(row["weighted_score"]))
            scored_rows.append((final_score, row))

        scored_rows.sort(key=lambda item: item[0], reverse=True)
        return [self._row_to_movie(row, round(float(score), 4)) for score, row in scored_rows[:limit]]

    def hybrid_recommend(self, title="", genres=None, limit=18):
        """Combine title similarity and selected genre intent in one result list."""
        genres = genres or []
        results = {}

        if title.strip():
            _, title_results = self.recommend_by_title(title, limit=limit)
            for rank, movie in enumerate(title_results):
                results[movie["movieId"]] = (limit - rank, movie)

        if genres:
            genre_results = self.recommend_by_genres(genres, limit=limit)
            for rank, movie in enumerate(genre_results):
                previous_score = results.get(movie["movieId"], (0, movie))[0]
                results[movie["movieId"]] = (previous_score + (limit - rank), movie)

        merged = sorted(results.values(), key=lambda item: item[0], reverse=True)
        return [movie for _, movie in merged[:limit]]

    def _find_best_title_index(self, title):
        query = self._normalize(title)
        if not query:
            return None

        normalized_titles = self.movies["clean_title"].apply(self._normalize).tolist()
        if query in normalized_titles:
            return normalized_titles.index(query)

        # First try substring search because users often type partial names.
        for idx, normalized_title in enumerate(normalized_titles):
            if query in normalized_title or normalized_title in query:
                return idx

        # Then use fuzzy matching for small typos, for example: "interstelar".
        close = get_close_matches(query, normalized_titles, n=1, cutoff=0.58)
        if close:
            return normalized_titles.index(close[0])
        return None

    def _normalized_popularity(self):
        values = self.movies["weighted_score"].to_numpy(dtype=float)
        if values.max() == values.min():
            return np.zeros_like(values)
        return (values - values.min()) / (values.max() - values.min())

    def _scale_rating(self, value):
        min_value = self.movies["weighted_score"].min()
        max_value = self.movies["weighted_score"].max()
        if max_value == min_value:
            return 0
        return (value - min_value) / (max_value - min_value)

    def _row_to_movie(self, row, match_score=None):
        genres = [genre for genre in str(row["genres"]).split("|") if genre]
        return {
            "movieId": int(row["movieId"]),
            "title": row["clean_title"],
            "full_title": row["title"],
            "year": row["year"],
            "genres": genres,
            "avg_rating": float(row["avg_rating"]),
            "rating_count": int(row["rating_count"]),
            "weighted_score": round(float(row["weighted_score"]), 2),
            "tags": str(row.get("tag_text", ""))[:160],
            "match_score": match_score,
        }
