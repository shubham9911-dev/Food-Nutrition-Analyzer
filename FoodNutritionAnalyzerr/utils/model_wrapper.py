import numpy as np

class FoodHealthModel:
    def __init__(self, features, coef, intercept):
        self.features = features
        self.coef = np.array(coef, dtype=float)
        self.intercept = float(intercept)

    def predict(self, food_dict):
        X = np.array(
            [food_dict.get(f, 0.0) for f in self.features],
            dtype=float
        )

        z = np.dot(self.coef, X) + self.intercept
        prob_healthy = 1 / (1 + np.exp(-z))

        label = "Healthy 🟢" if prob_healthy >= 0.5 else "Unhealthy 🔴"
        return label, float(prob_healthy)
