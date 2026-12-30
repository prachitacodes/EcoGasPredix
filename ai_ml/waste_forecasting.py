
import os
import pandas as pd
import numpy as np



# ==========================================
# 1. LOAD WASTE DATASET
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FILE_PATH = os.path.join(
    BASE_DIR, "data", "waste_data.csv"
)


def load_waste_data():

    if not os.path.exists(FILE_PATH):
        raise FileNotFoundError(
            f"Waste dataset not found: {FILE_PATH}"
        )

    data = pd.read_csv(FILE_PATH)

    required_columns = [
        "date",
        "food_waste_kg",
        "vegetable_waste_kg",
        "fruit_waste_kg"
    ]

    for column in required_columns:
        if column not in data.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    return data


# ==========================================
# 2. DATA CLEANING
# ==========================================

def clean_waste_data(data):

    data = data.copy()

    data["date"] = pd.to_datetime(
        data["date"], errors="coerce"
    )

    waste_columns = [
        "food_waste_kg",
        "vegetable_waste_kg",
        "fruit_waste_kg"
    ]

    for column in waste_columns:
        data[column] = pd.to_numeric(
            data[column], errors="coerce"
        )

    data = data.dropna(
        subset=["date"] + waste_columns
    )

    if (data[waste_columns] < 0).any().any():
        raise ValueError(
            "Negative waste values found in dataset."
        )

    # Calculate total waste
    data["total_waste_kg"] = data[
        waste_columns
    ].sum(axis=1)

    # Sort by date
    data = data.sort_values("date")

    # Combine records belonging to the same date
    data = data.groupby(
        "date", as_index=False
    )["total_waste_kg"].sum()

    return data


# ==========================================
# 3. WASTE DATA ANALYSIS
# ==========================================

def analyze_waste_data(data):

    waste_columns = [
        "food_waste_kg",
        "vegetable_waste_kg",
        "fruit_waste_kg"
    ]

    return {
        "total_records": int(len(data)),
        "missing_values": int(data.isnull().sum().sum()),
        "average_total_waste_kg": round(
            float(data["total_waste_kg"].mean()), 2
        ),
        "minimum_total_waste_kg": round(
            float(data["total_waste_kg"].min()), 2
        ),
        "maximum_total_waste_kg": round(
            float(data["total_waste_kg"].max()), 2
        ),
        "average_food_waste_kg": round(
            float(data["food_waste_kg"].mean()), 2
        ) if "food_waste_kg" in data else None,
        "average_vegetable_waste_kg": round(
            float(data["vegetable_waste_kg"].mean()), 2
        ) if "vegetable_waste_kg" in data else None,
        "average_fruit_waste_kg": round(
            float(data["fruit_waste_kg"].mean()), 2
        ) if "fruit_waste_kg" in data else None
    }


# ==========================================
# 4. MOVING AVERAGE FORECASTING
# ==========================================

def forecast_waste(historical_data=None, forecast_days=7):

    try:

        if historical_data is None:
            raw_data = load_waste_data()
        else:
            raw_data = pd.DataFrame(historical_data)

        if not isinstance(forecast_days, int) or not 1 <= forecast_days <= 30:
            raise ValueError(
                "Forecast days must be between 1 and 30."
            )

        data = clean_waste_data(raw_data)

        if len(data) < 5:
            raise ValueError(
                "At least 5 valid daily records are required."
            )

        # Use latest 7 observations
        recent_data = data.tail(7)

        average_waste = float(
            recent_data["total_waste_kg"].mean()
        )

        last_date = data["date"].max()

        predictions = []

        for day in range(1, forecast_days + 1):

            future_date = last_date + pd.Timedelta(
                days=day
            )

            predictions.append({
                "date": future_date.strftime("%Y-%m-%d"),
                "predicted_waste_kg": round(
                    average_waste, 2
                )
            })

        return {
            "success": True,
            "model": "Moving Average",
            "forecast_days": forecast_days,
            "historical_records": len(data),
            "average_waste_kg": round(
                average_waste, 2
            ),
            "predictions": predictions
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


# ==========================================
# 5. MODEL EVALUATION
# ==========================================

def evaluate_forecast(data):

    try:
        data = clean_waste_data(data)

        if len(data) < 6:
            raise ValueError(
                "At least 6 records are required for evaluation."
            )

        values = data["total_waste_kg"].tolist()

        actual_values = []
        predicted_values = []

        for index in range(5, len(values)):

            previous_values = values[max(0, index - 7):index]

            prediction = sum(previous_values) / len(previous_values)

            predicted_values.append(prediction)
            actual_values.append(values[index])

        errors = [
            abs(actual - predicted)
            for actual, predicted in zip(
                actual_values, predicted_values
            )
        ]

        mae = sum(errors) / len(errors)

        return {
            "success": True,
            "model": "Moving Average",
            "mae_kg": round(mae, 2),
            "evaluated_records": len(actual_values)
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }

# ==========================================
# 6. RUN MODULE DIRECTLY FOR TESTING
# ==========================================

if __name__ == "__main__":

    try:

        raw_data = load_waste_data()

        print("\nWASTE DATASET")
        print(raw_data)

        cleaned_data = clean_waste_data(raw_data)

        print("\nWASTE ANALYSIS")
        print(analyze_waste_data(cleaned_data))

        print("\n7-DAY WASTE FORECAST")
        print(forecast_waste(forecast_days=7))

        print("\nMODEL EVALUATION")
        print(evaluate_forecast(raw_data))

    except Exception as error:

        print("Error:", error)
