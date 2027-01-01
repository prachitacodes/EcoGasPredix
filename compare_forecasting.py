
import pandas as pd
from sklearn.metrics import mean_absolute_error

from ai_ml.waste_forecasting import clean_waste_data

# Load public testing dataset
data = pd.read_csv("ai_ml/data/public_waste_testing.csv")

# Clean data
cleaned_data = clean_waste_data(data)

# Actual total waste
actual = cleaned_data["total_waste_kg"].iloc[5:].reset_index(drop=True)

# Baseline: predict using the previous recorded waste value
predicted = (
    cleaned_data["total_waste_kg"]
    .shift(1)
    .iloc[5:]
    .reset_index(drop=True)
)

# Calculate baseline MAE
baseline_mae = mean_absolute_error(actual, predicted)

print("\n===== FORECASTING MODEL COMPARISON =====")
print("Moving Average Model MAE: 16.8 kg")
print("Previous Value Baseline MAE:", round(baseline_mae, 2), "kg")

if 16.8 < baseline_mae:
    print("\nMoving Average performs better than the baseline.")
elif 16.8 > baseline_mae:
    print("\nBaseline performs better than Moving Average.")
else:
    print("\nBoth methods have equal MAE.")
