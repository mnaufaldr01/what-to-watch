# src/app.py
import pandas as pd
import streamlit as st
from features import prepare_dataframe
from model_content import ContentModel
from recommender import recommend, MOOD_TO_GENRES
from storage import load_ratings, save_rating

st.set_page_config(page_title="My Movie Recs", layout="wide")
st.title("🎬 My Movie Recommender")

@st.cache_data
def load_df():
    return prepare_dataframe(pd.read_csv("data/movies_db.csv"))

@st.cache_resource
def load_model(dfp):
    cm = ContentModel().fit(dfp["text"].values)
    return cm

dfp = load_df()
cm = load_model(dfp)

# Inputs
mood = st.selectbox("How do you feel?", list(MOOD_TO_GENRES.keys()), index=0)
all_genres = sorted({g for xs in dfp["genres_list"] for g in xs})
sel_genres = st.multiselect("Pick genres", all_genres, default=[])
yr_min, yr_max = int(dfp["release_year"].min()), int(dfp["release_year"].max())
year_range = st.slider("Year range", min_value=yr_min, max_value=yr_max, value=(max(yr_min, yr_max-20), yr_max))

alpha = st.slider("Content weight", 0.0, 1.0, 0.6, 0.05)

if st.button("Recommend"):
    recs = recommend(dfp, cm, mood, sel_genres, year_range, k=12, alpha=alpha)
    if recs.empty:
        st.warning("No results, broaden your filters.")
    else:
        for _, r in recs.iterrows():
            st.markdown(f"**{r['movie_key']}**")
            st.caption(", ".join(r["genres_list"]))
            with st.form(f"rate-{r['movie_key']}"):
                stars = st.slider("Rate it", 0.5, 5.0, 3.0, 0.5, key=r["movie_key"])
                if st.form_submit_button("Save rating"):
                    save_rating(r["movie_key"], stars)
                    st.success("Saved. Run again to refresh recommendations.")

st.sidebar.header("Your ratings")
rs = load_ratings()
st.sidebar.dataframe(rs.sort_values("ts", ascending=False), use_container_width=True, hide_index=True)
