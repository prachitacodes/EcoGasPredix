
import pandas as pd

from waste_forecasting import (
    clean_waste_data,
    forecast_waste,
    evaluate_forecast
)

# Load only the public testing dataset
file_path = "ai_ml/data/public_waste_testing.csv"

data = pd.read_csv(file_path)

print("\n===== PUBLIC DATASET TESTING =====")

print("\nTotal input records:")
print(len(data))

# Clean the dataset
cleaned_data = clean_waste_data(data)

print("\nCleaned records:")
print(len(cleaned_data))

print("\nDate range:")
print(cleaned_data["date"].min(), "to", cleaned_data["date"].max())

# Run forecasting evaluation
print("\n===== MODEL EVALUATION =====")

evaluation = evaluate_forecast(cleaned_data)
print(evaluation)

# Generate a 7-day forecast
print("\n===== 7-DAY FORECAST =====")

forecast = forecast_waste(
    cleaned_data,
    forecast_days=7
)

print(forecast)
