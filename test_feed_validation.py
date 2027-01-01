
import pandas as pd

from ai_ml.feed_optimization import (
    analyze_feedstock,
    optimize_feed
)

# Valid test data
valid_data = pd.DataFrame({
    "food_waste_kg": [25, 30],
    "vegetable_waste_kg": [12, 15],
    "fruit_waste_kg": [8, 10]
})

print("\n========== VALID DATA ==========")
print(optimize_feed(valid_data))

# Test 1: Missing column
print("\n========== MISSING COLUMN ==========")

missing_data = pd.DataFrame({
    "food_waste_kg": [25],
    "vegetable_waste_kg": [12]
})

print(optimize_feed(missing_data))

# Test 2: Negative quantity
print("\n========== NEGATIVE VALUE ==========")

negative_data = pd.DataFrame({
    "food_waste_kg": [25],
    "vegetable_waste_kg": [-12],
    "fruit_waste_kg": [8]
})

print(optimize_feed(negative_data))

# Test 3: Invalid text
print("\n========== INVALID VALUE ==========")

invalid_data = pd.DataFrame({
    "food_waste_kg": ["abc"],
    "vegetable_waste_kg": [12],
    "fruit_waste_kg": [8]
})

print(optimize_feed(invalid_data))

# Test 4: Empty dataset
print("\n========== EMPTY DATA ==========")

empty_data = pd.DataFrame(columns=[
    "food_waste_kg",
    "vegetable_waste_kg",
    "fruit_waste_kg"
])

print(optimize_feed(empty_data))

# Test 5: Invalid plant parameter
print("\n========== INVALID PLANT PARAMETER ==========")

print(
    optimize_feed(
        valid_data,
        plant_parameters={"ph": 20}
    )
)

# Test 6: Dictionary input
print("\n========== DICTIONARY INPUT ==========")

dictionary_data = {
    "food_waste_kg": [25, 30],
    "vegetable_waste_kg": [12, 15],
    "fruit_waste_kg": [8, 10]
}

print(optimize_feed(dictionary_data))

print("\n========== ALL TESTS COMPLETED ==========")
