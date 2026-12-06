from sklearn.feature_extraction.text import TfidfVectorizer

class NLPProcessor():
    def __init__(self):
        self.vectorizer = TfidfVectorizer()
    def train_vectorizer(self, sentences):
        features = self.vectorizer.fit_transform(sentences)
        return features
    def transform_text(self, text):
        features = self.vectorizer.transform([text])
        return features