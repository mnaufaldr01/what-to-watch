# src/model_content.py
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class ContentModel:
    def __init__(self):
        self.vec = TfidfVectorizer(ngram_range=(1,2), min_df=2, stop_words="english")
        self.X = None

    def fit(self, texts):
        self.X = self.vec.fit_transform(texts)
        return self

    def query_vector(self, text: str):
        return self.vec.transform([text])

    def similarities_to_pool(self, q_vec, row_indices):
        # cosine similarity between query and selected rows in X
        return cosine_similarity(q_vec, self.X[row_indices, :]).ravel()
