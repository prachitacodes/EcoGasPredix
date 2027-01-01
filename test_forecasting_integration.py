
import pandas as pd

from ai_ml.waste_forecasting import forecast_waste

# Simulate the exact data format expected from backend
ai_data = [
    {
        "date": "2026-12-20",
        "food_waste_kg": 25.0,
        "vegetable_waste_kg": 12.0,
        "fruit_waste_kg": 8.0
    },
    {
        "date": "2026-12-21",
        "food_waste_kg": 28.0,
        "vegetable_waste_kg": 10.0,
        "fruit_waste_kg": 9.0
    },
    {
        "date": "2026-12-22",
        "food_waste_kg": 24.0,
        "vegetable_waste_kg": 14.0,
        "fruit_waste_kg": 7.0
    },
    {
        "date": "2026-12-23",
        "food_waste_kg": 30.0,
        "vegetable_waste_kg": 11.0,
        "fruit_waste_kg": 10.0
    },
    {
        "date": "2026-12-24",
        "food_waste_kg": 27.0,
        "vegetable_waste_kg": 13.0,
        "fruit_waste_kg": 8.0
    },
    {
        "date": "2026-12-25",
        "food_waste_kg": 32.0,
        "vegetable_waste_kg": 15.0,
        "fruit_waste_kg": 11.0
    },
    {
        "date": "2026-12-26",
        "food_waste_kg": 29.0,
        "vegetable_waste_kg": 12.0,
        "fruit_waste_kg": 9.0
    }
]

result = forecast_waste(
    pd.DataFrame(ai_data),
    forecast_days=7
)

print("\n===== BACKEND FORMAT FORECAST TEST =====")
print(result)
