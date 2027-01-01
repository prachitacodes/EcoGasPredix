
import os
import pandas as pd

# ==========================================
# 1. LOAD WASTE DATASET
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FILE_PATH = os.path.join(BASE_DIR, "data", "waste_data.csv")


def load_waste_data():

    if not os.path.exists(FILE_PATH):
        raise FileNotFoundError(f"Dataset not found: {FILE_PATH}")

    return pd.read_csv(FILE_PATH)


# ==========================================
# 2. CLEAN WASTE DATA
# ==========================================

def clean_waste_data(data):

    data = data.copy()

    required_columns = [
        "date",
        "food_waste_kg",
        "vegetable_waste_kg",
        "fruit_waste_kg"
    ]

    for column in required_columns:
        if column not in data.columns:
            raise ValueError(f"Missing column: {column}")

    data["date"] = pd.to_datetime(data["date"], errors="coerce")

    waste_columns = [
        "food_waste_kg",
        "vegetable_waste_kg",
        "fruit_waste_kg"
    ]

    for column in waste_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    data = data.dropna(subset=required_columns)

    if (data[waste_columns] < 0).any().any():
        raise ValueError("Negative waste values found.")

    data["total_waste_kg"] = data[waste_columns].sum(axis=1)

    data = data.sort_values("date")

    return data


# ==========================================
# 3. BASIC WASTE ANALYSIS
# ==========================================

def analyze_waste(data):

    data = clean_waste_data(data)

    waste_columns = [
        "food_waste_kg",
        "vegetable_waste_kg",
        "fruit_waste_kg"
    ]

    # Check for empty dataset
    if data.empty:
        return {
            "success": False,
            "error": "No valid waste records available for analysis."
        }

    analysis = {}

    analysis["total_records"] = int(len(data))

    analysis["total_waste_kg"] = round(
        float(data["total_waste_kg"].sum()), 2
    )

    analysis["average_daily_waste_kg"] = round(
        float(data["total_waste_kg"].mean()), 2
    )

    analysis["minimum_daily_waste_kg"] = round(
        float(data["total_waste_kg"].min()), 2
    )

    analysis["maximum_daily_waste_kg"] = round(
        float(data["total_waste_kg"].max()), 2
    )

    # Category-wise analysis
    category_analysis = {}

    for column in waste_columns:

        total = float(data[column].sum())

        percentage = (
            total / analysis["total_waste_kg"] * 100
            if analysis["total_waste_kg"] > 0
            else 0
        )

        category_analysis[column] = {
            "total_kg": round(total, 2),
            "average_kg": round(float(data[column].mean()), 2),
            "percentage": round(percentage, 2),
        }

    analysis["category_analysis"] = category_analysis

    # Highest waste category
    highest_category = max(
        waste_columns,
        key=lambda column: data[column].sum()
    )

    analysis["highest_waste_category"] = highest_category

    # Daily waste records
    daily_records = []

    for _, row in data.iterrows():

        daily_records.append(
            {
                "date": row["date"].strftime("%Y-%m-%d"),
                "total_waste_kg": round(
                    float(row["total_waste_kg"]), 2
                ),
            }
        )

    analysis["daily_records"] = daily_records

    return {
        "success": True,
        "analysis": analysis
    }


# ==========================================
# 4. WASTE TREND ANALYSIS
# ==========================================

def analyze_waste_trend(data):

    data = clean_waste_data(data)

    # Check for empty dataset
    if data.empty:
        return {
            "success": False,
            "error": "No valid waste records available for trend analysis."
        }

    # At least 2 records are required
    if len(data) < 2:
        return {
            "success": False,
            "error": "At least 2 records are required for trend analysis."
        }

    first_waste = float(data.iloc[0]["total_waste_kg"])

    last_waste = float(data.iloc[-1]["total_waste_kg"])

    change = last_waste - first_waste

    if change > 0:
        trend = "Increasing"

    elif change < 0:
        trend = "Decreasing"

    else:
        trend = "Stable"

    return {
        "success": True,
        "trend": trend,
        "first_record_waste_kg": round(first_waste, 2),
        "latest_record_waste_kg": round(last_waste, 2),
        "change_kg": round(change, 2),
    }


# ==========================================
# 5. RUN MODULE
# ==========================================

if __name__ == "__main__":

    try:

        data = load_waste_data()

        print("\nWASTE DATASET")
        print(data)

        print("\nWASTE ANALYSIS")
        print(analyze_waste(data))

        print("\nWASTE TREND ANALYSIS")
        print(analyze_waste_trend(data))

    except Exception as error:

        print("Error:", error)
