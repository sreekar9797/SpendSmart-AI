import joblib
from pathlib import Path

# Load the trained model
MODEL_PATH = (
    Path(__file__).parent / "expense_classifier.pkl"
)

model = joblib.load(MODEL_PATH)

print("Welcome to SpendSmart AI")
print("Automatic Expense Classification")
print("Type exit to stop the program.")

while True:

    description = input(
        "\nEnter expense description: "
    ).strip()

    if description.lower() == "exit":
        print("Program closed.")
        break

    if not description:
        print("Please enter a description.")
        continue

    prediction = model.predict([description])[0]

    print("Predicted Category:", prediction)