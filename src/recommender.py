# src/recommender.py
import numpy as np
import pandas as pd
from storage import load_ratings
from model_content import ContentModel

MOOD_TO_GENRES = {
    "Happy": ["Comedy","Adventure","Family","Animation","Music"],
    "Sad": ["Drama","Romance"],
    "Scared": ["Horror","Thriller","Mystery"],
    "Excited": ["Action","Sci-Fi","Adventure","Crime"],
    "Thoughtful": ["Documentary","Drama","History","Biography"],
    "Chill": ["Romance","Comedy","Music","Family"],
    "Surprise me": [],
}

def build_query_text(selected_genres, mood, mood_map):
    mood_genres = mood_map.get(mood, [])
    tokens = list(dict.fromkeys([*(selected_genres or []), *mood_genres]))
    return " ".join(tokens) if tokens else "movie film"

def filter_pool(df, year_range, selected_genres):
    lo, hi = year_range
    mask = df["release_year"].fillna(0).between(lo, hi)
    if selected_genres:
        mask &= df["genres_list"].apply(lambda xs: any(g in xs for g in selected_genres))
    return df[mask].copy()

def cf_score_from_ratings(df, content_model: ContentModel, pool_idx):
    r = load_ratings()
    if r.empty:
        return np.zeros(len(pool_idx))
    rated = df.merge(r, on="movie_key", how="inner")
    if rated.empty:
        return np.zeros(len(pool_idx))

    # weight positives more than neutrals
    stars = rated["user_rating"].astype(float).clip(0.5, 5.0).values
    weights = (stars - 3.0) / 2.0   # >0 means liked
    pos = weights > 0
    if not pos.any():
        return np.zeros(len(pool_idx))

    rated_rows = rated.index[pos]
    rated_W = weights[pos][:, None]

    # centroid of liked items in TF-IDF space
    rated_vecs = content_model.X[rated_rows, :]
    centroid = rated_vecs.multiply(rated_W).sum(axis=0)
    denom = np.sqrt(centroid.multiply(centroid).sum())
    if denom == 0:
        return np.zeros(len(pool_idx))
    from sklearn.metrics.pairwise import cosine_similarity
    return cosine_similarity(centroid, content_model.X[pool_idx, :]).ravel()

def recommend(df, content_model, mood, selected_genres, year_range, k=20, alpha=0.6, mood_map=MOOD_TO_GENRES):
    pool = filter_pool(df, year_range, selected_genres)
    if pool.empty:
        return pool

    q_text = build_query_text(selected_genres, mood, mood_map)
    q_vec = content_model.query_vector(q_text)
    content_sim = content_model.similarities_to_pool(q_vec, pool.index)

    cf_sim = cf_score_from_ratings(df, content_model, pool.index)
    beta = 1.0 - alpha
    score = alpha * content_sim + beta * cf_sim

    # avoid recommending already-rated items
    rated = load_ratings()
    if not rated.empty:
        pool = pool[~pool["movie_key"].isin(rated["movie_key"])]

    pool = pool.assign(content_score=content_sim[:len(pool)], cf_score=cf_sim[:len(pool)], score=score[:len(pool)])
    return pool.sort_values("score", ascending=False).head(k)
