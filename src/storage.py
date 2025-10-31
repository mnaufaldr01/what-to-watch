# src/storage.py
import os
import pandas as pd
from datetime import datetime

RATINGS_PATH = "data/user_ratings.csv"

import os
import pandas as pd

RATINGS_PATH = "data/user_ratings.csv"  # adjust if needed

def load_ratings(path: str = RATINGS_PATH, create_if_missing: bool = True) -> pd.DataFrame:
    cols = ["movie_key", "user_rating", "ts"]

    # If file is missing, optionally create it (and its parent folders)
    if not os.path.exists(path):
        if create_if_missing:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            pd.DataFrame(columns=cols).to_csv(path, index=False)
        return pd.DataFrame(columns=cols)

    # Try to read existing file
    try:
        r = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        # File exists but is empty → initialize headers
        r = pd.DataFrame(columns=cols)
        r.to_csv(path, index=False)
        return r

    # Validate/normalize columns
    if not set(cols).issubset(r.columns):
        # If malformed, reset to correct schema
        r = pd.DataFrame(columns=cols)
        r.to_csv(path, index=False)
        return r

    # Optional: enforce dtypes
    r = r[cols].copy()
    r["movie_key"] = r["movie_key"].astype(str)
    r["user_rating"] = pd.to_numeric(r["user_rating"], errors="coerce")
    r["ts"] = r["ts"].astype(str)

    return r


def save_rating(movie_key: str, stars: float):
    r = load_ratings()
    r = r[r["movie_key"] != movie_key]  # upsert by key
    r = pd.concat([r, pd.DataFrame([{
        "movie_key": movie_key,
        "user_rating": float(stars),
        "ts": datetime.utcnow().isoformat()
    }])], ignore_index=True)
    r.to_csv(RATINGS_PATH, index=False)
