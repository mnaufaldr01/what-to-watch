# src/features.py
import ast
import pandas as pd

def parse_genres(x):
    if pd.isna(x):
        return []
    if isinstance(x, list):
        return x
    s = str(x)
    try:
        v = ast.literal_eval(s)
        if isinstance(v, list):
            return [str(g).strip() for g in v]
    except Exception:
        pass
    return [t.strip() for t in s.split(",") if t.strip()]

def prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    need = ["titleText", "release_year"]
    for c in need:
        if c not in df.columns:
            raise KeyError(f"Missing required column: {c}")
    df = df.copy()
    df["release_year"] = df["release_year"].astype("Int64")
    df["movie_key"] = df["titleText"].astype(str).str.strip() + " (" + df["release_year"].astype(str) + ")"
    df["genres_list"] = df["genres"].apply(parse_genres) if "genres" in df.columns else [[]]*len(df)
    df["plot"] = df["plot"].fillna("")
    df["text"] = df["genres_list"].apply(lambda xs: " ".join(xs)) + " " + df["plot"]
    return df
