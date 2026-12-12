import pandas as pd
import joblib

from pathlib import Path
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import r2_score

# File locations
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "monthly_expenses.csv"

MODEL_PATH = BASE_DIR / "models" / "expense_forecast.pkl"

# Load historical dataset
df = pd.read_csv(DATA_PATH)

df = df.sort_values("month").reset_index(drop=True)

print("Dataset loaded successfully!")
print("Total records:", len(df))

# Convert months into numerical values
df["month_number"] = range(1, len(df) + 1)

# Input and output
X = df[["month_number"]]
y = df["total_expenses"]

# First 9 months for training
X_train = X.iloc[:-3]
y_train = y.iloc[:-3]

# Last 3 months for testing
X_test = X.iloc[-3:]
y_test = y.iloc[-3:]

# Create Linear Regression model
model = LinearRegression()

# Train the model
model.fit(X_train, y_train)

print("Model trained successfully!")

# Evaluate model
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)

r2 = r2_score(y_test, predictions)

print(f"Mean Absolute Error: Rs. {mae:.2f}")
print(f"R2 Score: {r2:.4f}")

# Retrain using all available records
model.fit(X, y)

# Predict next month
next_month = pd.DataFrame({
    "month_number": [len(df) + 1]
})

predicted_expense = max(
    0, float(model.predict(next_month)[0])
)

next_month_name = (
    pd.Period(df["month"].iloc[-1], freq="M") + 1
)

print("\nFuture Expense Prediction")
print("Month:", next_month_name)

print(
    f"Predicted Expense: Rs. {predicted_expense:.2f}"
)

# Save model and training information
joblib.dump({
    "model": model,
    "last_month": df["month"].iloc[-1],
    "last_month_number": len(df)
}, MODEL_PATH)

print("\nForecast model saved successfully!")
print("Model location:", MODEL_PATH)