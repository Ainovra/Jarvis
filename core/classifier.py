from sklearn.linear_model import LogisticRegression
class IntentClassifier:
    def __init__(self):
        self.model = LogisticRegression()
        self.is_trained = False

    def train(self, X, y):
        self.model.fit(X, y)
        self.is_trained = True

    def predict(self, X):
        if not self.is_trained:
            raise Exception("Model is not trained yet.")
        return self.model.predict(X)