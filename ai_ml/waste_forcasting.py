import pandas as pd
import os

# Get the path of the CSV filefile_path = os.path.join("data", "waste_data.csv")
base_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(base_dir, "data", "waste_data.csv")
# Read the dataset
data = pd.read_csv(file_path)

# Display the dataset
print("MessGas Waste Dataset:")
print(data)

# Display basic information
print("\nDataset Information:")
print(data.info())

# Display total waste
data["total_waste_kg"] = (
    data["food_waste_kg"]
    + data["vegetable_waste_kg"]
    + data["fruit_waste_kg"]
)

print("\nTotal Waste Records:")
print(data[["date", "total_waste_kg"]])
# Check for missing values
print("\nMissing Values:")
print(data.isnull().sum())

# Check data types
print("\nData Types:")
print(data.dtypes)

# Convert date column into datetime format
data["date"] = pd.to_datetime(data["date"], errors="coerce")

# Check for duplicate dates
print("\nDuplicate Dates:")
print(data["date"].duplicated().sum())

# Check for negative waste values
waste_columns = [
    "food_waste_kg",
    "vegetable_waste_kg",
    "fruit_waste_kg"
]

print("\nNegative Values:")
print((data[waste_columns] < 0).sum())
# Sort data by date
data = data.sort_values(by="date")

# Calculate average waste
print("\nAverage Food Waste:")
print(data["food_waste_kg"].mean())

print("\nAverage Vegetable Waste:")
print(data["vegetable_waste_kg"].mean())

print("\nAverage Fruit Waste:")
print(data["fruit_waste_kg"].mean())

print("\nAverage Total Waste:")
print(data["total_waste_kg"].mean())

# Display minimum and maximum total waste
print("\nMinimum Total Waste:")
print(data["total_waste_kg"].min())

print("\nMaximum Total Waste:")
print(data["total_waste_kg"].max())