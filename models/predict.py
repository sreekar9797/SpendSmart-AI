import joblib
from pathlib import Path
from functools import lru_cache

# Trained model location
MODEL_PATH = (
    Path(__file__).parent / "expense_classifier.pkl"
)


# Load the trained model
@lru_cache(maxsize=1)
def load_model():

    return joblib.load(MODEL_PATH)


# Predict expense category
def predict_category(description):

    description = description.strip()

    if not description:
        return "Others", 0.0

    model = load_model()

    prediction = model.predict([description])[0]

    probabilities = model.predict_proba(
        [description]
    )[0]

    confidence = float(max(probabilities)) * 100

    return prediction, confidence


# Test prediction
if __name__ == "__main__":

    category, confidence = predict_category(
        "Petrol refill"
    )

    print("Predicted Category:", category)

    print(f"Model Confidence: {confidence:.2f}%")