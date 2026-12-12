import pandas as pd
import joblib

from pathlib import Path
from functools import lru_cache

# File locations
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "monthly_expenses.csv"

MODEL_PATH = BASE_DIR / "models" / "expense_forecast.pkl"


# Load trained forecast model
@lru_cache(maxsize=1)
def load_forecast_model():

    return joblib.load(MODEL_PATH)


# Load historical expense records
def get_historical_expenses():

    df = pd.read_csv(DATA_PATH)

    df = df.sort_values("month")

    return df.reset_index(drop=True)


# Predict future monthly expenses
def predict_future_expenses(months=1):

    if not 1 <= months <= 6:
        raise ValueError("Select between 1 and 6 months.")

    saved_data = load_forecast_model()

    model = saved_data["model"]

    last_month = pd.Period(
        saved_data["last_month"],
        freq="M"
    )

    last_month_number = saved_data[
        "last_month_number"
    ]

    future_records = []

    for i in range(1, months + 1):

        future_month_number = (
            last_month_number + i
        )

        input_data = pd.DataFrame({
            "month_number": [
                future_month_number
            ]
        })

        prediction = float(
            model.predict(input_data)[0]
        )

        prediction = max(0, prediction)

        future_month = last_month + i

        future_records.append({
            "month": str(future_month),
            "predicted_expenses": round(
                prediction, 2
            )
        })

    return pd.DataFrame(future_records)


# Test the forecasting model
if __name__ == "__main__":

    print("SpendSmart AI - Expense Forecast")

    print("\nHistorical Expenses:")

    print(get_historical_expenses())

    print("\nNext 3 Months Prediction:")

    print(
        predict_future_expenses(3)
    )