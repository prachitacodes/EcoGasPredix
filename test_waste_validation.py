
import pandas as pd

from ai_ml.waste_analysis import (
    analyze_waste,
    analyze_waste_trend
)

data = pd.read_csv("ai_ml/data/public_waste_testing.csv")


def test_case(name, test_data):
    print("\n==========", name, "==========")

    try:
        result = analyze_waste(test_data)
        print(result)
    except Exception as e:
        print("Error handled:", e)


# Test 1: Valid data
test_case("VALID DATA", data)

# Test 2: Missing required column
missing_column = data.drop(columns=["fruit_waste_kg"])
test_case("MISSING COLUMN", missing_column)

# Test 3: Negative waste quantity
negative_data = data.copy()
negative_data.loc[0, "food_waste_kg"] = -10
test_case("NEGATIVE VALUE", negative_data)

# Test 4: Empty dataset
empty_data = data.iloc[0:0]
test_case("EMPTY DATA", empty_data)

# Test 5: Waste trend
print("\n========== WASTE TREND ==========")
try:
    print(analyze_waste_trend(data))
except Exception as e:
    print("Error handled:", e)
