# MovieScout - Movie Recommendation System

MovieScout is a polished Flask website for content-based movie recommendations. Users can sign up, log in, search by movie name, choose genres, generate recommendations, view movie details, and save favorites.

The project is designed as a AI/ML + full-stack web project.

---

## Features

- User signup and login
- Password hashing for safer authentication
- Personalized dashboard for logged-in users
- Movie-name based recommendations
- Genre-based recommendations
- Hybrid recommendations using both movie name and genre
- Favorite movie saving/removing
- Recent search history
- Search suggestions while typing
- Responsive, polished UI
- MovieLens latest-small dataset support
- Built-in seed dataset so the app runs immediately
- Effective comments inside important code files

---

## Tech Stack

| Area | Technology |
|---|---|
| Backend | Python 3.10+, Flask |
| Frontend | HTML, CSS, JavaScript, Jinja templates |
| Database | SQLite with Flask-SQLAlchemy |
| Authentication | Flask-Login, Werkzeug password hashing |
| ML / Recommendation | pandas, scikit-learn, TF-IDF, cosine similarity |
| Dataset | MovieLens latest-small or included sample dataset |

---

## Recommendation Logic

This is a **content-based recommendation system**.

The recommender uses movie metadata:

- Movie title
- Genres
- Tags
- Average rating
- Rating count

Then it creates a text representation for every movie and converts that text into numerical vectors using **TF-IDF**. Similar movies are found using **cosine similarity**. A small weighted-rating signal is also used so that movies with better rating strength appear higher.

---

## Folder Structure

```text
movie_recommendation_system/
│
├── app.py                         # Application entry point
├── config.py                      # Flask configuration
├── requirements.txt               # Python dependencies
├── README.md                      # Project documentation
├── .env.example                   # Example environment variables
├── .gitignore
│
├── app/
│   ├── __init__.py                # Flask app factory and extension setup
│   ├── models.py                  # User, Favorite, SearchHistory database models
│   ├── recommender.py             # Content-based recommendation engine
│   └── routes.py                  # Flask routes/controllers
│
├── data/
│   ├── sample_movies.csv          # Small fallback dataset
│   ├── sample_ratings.csv         # Ratings for fallback dataset
│   ├── sample_tags.csv            # Tags for fallback dataset
│   └── README.md
│
├── scripts/
│   └── download_dataset.py        # Downloads MovieLens latest-small dataset
│
├── static/
│   ├── css/styles.css             # Website styling
│   └── js/main.js                 # Small frontend interactions
│
└── templates/
    ├── base.html
    ├── index.html
    ├── auth.html
    ├── dashboard.html
    ├── recommendations.html
    ├── favorites.html
    ├── movie.html
    ├── 404.html
    └── partials/movie_card.html
```

---

## How to Run This Project

### Step 1: Extract the ZIP file

Extract the project ZIP and open the folder in VS Code or any editor.

---

### Step 2: Create a virtual environment

Use Python 3.10 or newer. Python 3.11 or 3.12 is recommended for the smoothest setup.


#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

#### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

If PowerShell blocks activation on Windows, open **Command Prompt** inside the project folder and run:

```bash
venv\Scripts\activate.bat
```

---

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

---

### Step 4: Optional - Download the full MovieLens latest-small dataset

The project already runs with the included sample dataset.

For better recommendations, download MovieLens latest-small:

```bash
python scripts/download_dataset.py
```

This creates:

```text
data/ml-latest-small/
```

After downloading the dataset, restart the Flask server so the recommender reloads the new data.

---

### Step 5: Start the website

```bash
python app.py
```

You should see output similar to:

```text
Running on http://127.0.0.1:5000
```

Open this address in your browser:

```text
http://127.0.0.1:5000
```

---

## How to View Live Demonstration

1. Run the Flask app using `python app.py`.
2. Open `http://127.0.0.1:5000` in your browser.
3. Click **Sign up** and create a test account.
4. Go to the dashboard.
5. Try a movie-name search, for example:
   - Toy Story
   - Inception
   - The Matrix
   - Interstellar
6. Select one or more genres like:
   - Action
   - Comedy
   - Sci-Fi
   - Romance
7. Click **Generate recommendations**.
8. Open a movie details page.
9. Save movies to favorites.
10. Open the Favorites page to verify saved movies.

---

## Screenshots

### 1. Home Page

![alt text](<screenshots/Home 1.png>)
![alt text](<screenshots/Home 2.png>)

### 2. Signup Page

![alt text](<screenshots/Sign Up.png>)

### 3. Login Page

![alt text](screenshots/Login.png)

### 4. Dashboard

![alt text](<screenshots/Dashboard 1.png>)
![alt text](<screenshots/Dashboard 2.png>)

### 5. Recommendation Results

![alt text](screenshots/Recommendation.png)

### 6. Movie Details Page

![alt text](<screenshots/Movie Details.png>)

### 7. Favorites Page

![alt text](screenshots/Favorite.png)

---

## User Instructions

After opening the website:

1. Create an account.
2. Login if you already have an account.
3. Use the dashboard search box to type a movie name.
4. Select genres if you want genre-based or hybrid results.
5. Click **Generate recommendations**.
6. Click **Details** to view movie information.
7. Click **Save** to add a movie to your favorites.
8. Visit the **Favorites** page to see saved movies.
9. Logout when finished.


## Troubleshooting

### Problem: `ModuleNotFoundError`

Run:

```bash
pip install -r requirements.txt
```

### Problem: Website opens but dataset count is small

That means the app is using the built-in sample dataset. Run:

```bash
python scripts/download_dataset.py
```

Then restart the server.

### Problem: Port 5000 is already in use

Stop the old Flask server or run:

```bash
flask --app app run --port 5001
```

Then open:

```text
http://127.0.0.1:5001
```

### Problem: Forgot test account password

Delete the SQLite database file from the `instance/` folder and restart the app.

---

## Future Improvements

- Add real movie posters using TMDB API
- Add collaborative filtering using user ratings
- Add admin dashboard
- Add movie review feature
- Deploy on Render, Railway, or PythonAnywhere
- Add Docker support

---

## Dataset Credit

This project supports the MovieLens latest-small dataset provided by GroupLens.

Official dataset page: https://grouplens.org/datasets/movielens/latest/
