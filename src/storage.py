# src/storage.py
import os
import pandas as pd
from datetime import datetime

RATINGS_PATH = "data/user_ratings.csv"

def load_ratings():
    if os.path.exists(RATINGS_PATH):
        r = pd.read_csv(RATINGS_PATH)
        if not {"movie_key","user_rating","ts"} <= set(r.columns):
            return pd.DataFrame(columns=["movie_key","user_rating","ts"])
        return r
    return pd.DataFrame(columns=["movie_key","user_rating","ts"])

def save_rating(movie_key: str, stars: float):
    r = load_ratings()
    r = r[r["movie_key"] != movie_key]  # upsert by key
    r = pd.concat([r, pd.DataFrame([{
        "movie_key": movie_key,
        "user_rating": float(stars),
        "ts": datetime.utcnow().isoformat()
    }])], ignore_index=True)
    r.to_csv(RATINGS_PATH, index=False)
