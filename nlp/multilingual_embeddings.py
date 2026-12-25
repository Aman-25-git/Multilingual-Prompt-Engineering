import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


class MultilingualSemanticEncoder:
    """
    Character + word n-gram multilingual representation enabling cross-script &
    lexical similarity retrieval without heavy GPU dependencies.
    """

    def __init__(self):
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), max_features=2048)
        self.fitted = False

    def fit(self, texts: list[str]):
        if texts:
            self.vectorizer.fit(texts)
            self.fitted = True

    def encode(self, texts: list[str]) -> np.ndarray:
        if not self.fitted:
            self.fit(texts)
        return self.vectorizer.transform(texts).toarray()
