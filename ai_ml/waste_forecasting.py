import os
import pandas as pd
import numpy as np


# ==========================================
# 1. DATASET CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FILE_PATH = os.path.join(
    BASE_DIR,
    "data",
    "waste_data.csv"
)

WASTE_COLUMNS = [
    "food_waste_kg",
    "vegetable_waste_kg",
    "fruit_waste_kg"
]

REQUIRED_COLUMNS = ["date"] + WASTE_COLUMNS


# ==========================================
# 2. LOAD WASTE DATASET
# ==========================================

def load_waste_data():

    if not os.path.exists(FILE_PATH):
        raise FileNotFoundError(
            f"Waste dataset not found: {FILE_PATH}"
        )

    data = pd.read_csv(FILE_PATH)

    for column in REQUIRED_COLUMNS:
        if column not in data.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    return data


# ==========================================
# 3. DATA CLEANING AND VALIDATION
# ==========================================

def clean_waste_data(data):

    if data is None:
        raise ValueError("Waste data is required.")

    data = pd.DataFrame(data).copy()

    if data.empty:
        raise ValueError("Waste dataset is empty.")

    for column in REQUIRED_COLUMNS:

        if column not in data.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    # Convert dates
    data["date"] = pd.to_datetime(
        data["date"],
        errors="coerce"
    )

    # Convert waste quantities
    for column in WASTE_COLUMNS:

        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    # Remove incomplete records
    data = data.dropna(
        subset=REQUIRED_COLUMNS
    )

    if data.empty:
        raise ValueError(
            "No valid waste records available."
        )

    # Reject infinite values
    if not np.isfinite(
        data[WASTE_COLUMNS].to_numpy(dtype=float)
    ).all():

        raise ValueError(
            "Infinite waste values found."
        )

    # Reject negative quantities
    if (data[WASTE_COLUMNS] < 0).any().any():

        raise ValueError(
            "Negative waste values found."
        )

    # Aggregate duplicate dates while preserving
    # individual waste categories
    data = data.groupby(
        "date",
        as_index=False
    )[WASTE_COLUMNS].sum()

    # Calculate total waste
    data["total_waste_kg"] = data[
        WASTE_COLUMNS
    ].sum(axis=1)

    # Chronological sorting
    data = data.sort_values(
        "date"
    ).reset_index(drop=True)

    return data


# ==========================================
# 4. WASTE DATA ANALYSIS
# ==========================================

def analyze_waste_data(data):

    data = clean_waste_data(data)

    return {

        "total_records": int(len(data)),

        "missing_values": int(
            data.isnull().sum().sum()
        ),

        "average_total_waste_kg": round(
            float(data["total_waste_kg"].mean()),
            2
        ),

        "minimum_total_waste_kg": round(
            float(data["total_waste_kg"].min()),
            2
        ),

        "maximum_total_waste_kg": round(
            float(data["total_waste_kg"].max()),
            2
        ),

        "average_food_waste_kg": round(
            float(data["food_waste_kg"].mean()),
            2
        ),

        "average_vegetable_waste_kg": round(
            float(data["vegetable_waste_kg"].mean()),
            2
        ),

        "average_fruit_waste_kg": round(
            float(data["fruit_waste_kg"].mean()),
            2
        )

    }


# ==========================================
# 5. WASTE FORECASTING
# ==========================================

def forecast_waste(waste_data, forecast_days=7):

    try:

        # Validate forecast duration
        if (
            isinstance(forecast_days, bool)
            or not isinstance(forecast_days, int)
            or not 1 <= forecast_days <= 30
        ):

            raise ValueError(
                "Forecast days must be between 1 and 30."
            )

        # Backend provides organisation-specific DataFrame
        if waste_data is None:

            return {
                "success": False,
                "status": "no_historical_data",
                "error": "No historical data available."
            }

        raw_data = pd.DataFrame(waste_data)

        # Handle organisations without historical records
        if raw_data.empty:

            return {
                "success": False,
                "status": "no_historical_data",
                "error": "No historical data available."
            }

        # Clean and validate records
        data = clean_waste_data(raw_data)

        # Minimum historical data requirement
        if len(data) < 5:

            return {
                "success": False,
                "status": "insufficient_historical_data",
                "error": (
                    "At least 5 valid daily records "
                    "are required for forecasting."
                )
            }

        # Select latest 7 available observations
        recent_data = data.tail(7)

        # Moving Average calculation
        average_waste = float(
            recent_data["total_waste_kg"].mean()
        )

        last_date = data["date"].max()

        predictions = []

        # Generate future predictions
        for day in range(1, forecast_days + 1):

            future_date = (
                last_date +
                pd.Timedelta(days=day)
            )

            predictions.append({

                "date": future_date.strftime(
                    "%Y-%m-%d"
                ),

                "predicted_waste_kg": round(
                    average_waste,
                    2
                )

            })

        return {

            "success": True,

            "model": "Moving Average",

            "forecast_days": forecast_days,

            "historical_records": int(len(data)),

            "average_waste_kg": round(
                average_waste,
                2
            ),

            "predictions": predictions

        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


# ==========================================
# 6. MODEL EVALUATION
# ==========================================

def evaluate_forecast(data):

    try:

        data = clean_waste_data(data)

        if len(data) < 6:

            raise ValueError(
                "At least 6 valid daily records "
                "are required for evaluation."
            )

        values = data[
            "total_waste_kg"
        ].to_numpy(dtype=float)

        actual_values = []
        predicted_values = []

        # Walk-forward validation
        for index in range(5, len(values)):

            previous_values = values[
                max(0, index - 7):index
            ]

            prediction = float(
                np.mean(previous_values)
            )

            predicted_values.append(
                prediction
            )

            actual_values.append(
                float(values[index])
            )

        # Calculate Mean Absolute Error
        errors = np.abs(
            np.array(actual_values) -
            np.array(predicted_values)
        )

        mae = float(np.mean(errors))

        return {

            "success": True,

            "model": "Moving Average",

            "mae_kg": round(mae, 2),

            "evaluated_records": int(
                len(actual_values)
            )

        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


# ==========================================
# 7. DIRECT MODULE TESTING
# ==========================================

if __name__ == "__main__":

    try:

        print("\n===== BIOPREDIX WASTE FORECASTING =====")

        raw_data = load_waste_data()

        print("\nORIGINAL DATA")
        print(raw_data)

        cleaned_data = clean_waste_data(
            raw_data
        )

        print("\nCLEANED DATA")
        print(cleaned_data)

        print("\nWASTE ANALYSIS")
        print(
            analyze_waste_data(cleaned_data)
        )

        print("\n7-DAY FORECAST")

        print(
            forecast_waste(
                cleaned_data,
                forecast_days=7
            )
        )

        print("\nMODEL EVALUATION")

        print(
            evaluate_forecast(raw_data)
        )

        print("\n===== TESTING COMPLETED =====")

    except Exception as error:

        print("\nERROR:", str(error))