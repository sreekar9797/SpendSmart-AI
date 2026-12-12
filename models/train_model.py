import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score
from sklearn.metrics import classification_report

# Step 1: Define file locations
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "expenses.csv"

MODEL_PATH = BASE_DIR / "models" / "expense_classifier.pkl"

# Step 2: Load the dataset
df = pd.read_csv(DATA_PATH)

print("Dataset loaded successfully!")
print("Total records:", len(df))

# Step 3: Prepare input and output
X = df["description"]
y = df["category"]

# Step 4: Split the dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

# Step 5: Create ML pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", MultinomialNB())
])

# Step 6: Train the model
model.fit(X_train, y_train)

print("Model trained successfully!")

# Step 7: Evaluate the model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print(f"Model Accuracy: {accuracy * 100:.2f}%")

print("\nClassification Report:")

print(classification_report(
    y_test,
    predictions,
    zero_division=0
))

# Step 8: Retrain using all available records
model.fit(X, y)

# Step 9: Save the trained model
joblib.dump(model, MODEL_PATH)

print("\nModel saved successfully!")
print("Model location:", MODEL_PATH)

# Step 10: Test sample predictions
sample_expenses = [
    "Chicken biryani",
    "Petrol refill",
    "Amazon shoes",
    "Electricity bill",
    "College fees",
    "Doctor consultation"
]

results = model.predict(sample_expenses)

print("\nSample Predictions:")

for description, category in zip(
    sample_expenses, results
):
    print(f"{description} --> {category}")