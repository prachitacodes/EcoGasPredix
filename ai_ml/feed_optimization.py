
import os
import pandas as pd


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
            f"Dataset not found: {FILE_PATH}"
        )

    return pd.read_csv(FILE_PATH)


# ==========================================
# 2. VALIDATE WASTE DATA
# ==========================================

def validate_waste_data(data):

    data = data.copy()

    waste_columns = [
        "food_waste_kg",
        "vegetable_waste_kg",
        "fruit_waste_kg"
    ]

    for column in waste_columns:

        if column not in data.columns:
            raise ValueError(
                f"Missing column: {column}"
            )

        data[column] = pd.to_numeric(
            data[column], errors="coerce"
        )

    if data[waste_columns].isnull().any().any():
        raise ValueError(
            "Missing or invalid waste quantities found."
        )

    if (data[waste_columns] < 0).any().any():
        raise ValueError(
            "Waste quantity cannot be negative."
        )

    return data


# ==========================================
# 3. FEEDSTOCK ANALYSIS
# ==========================================

def analyze_feedstock(data):

    data = validate_waste_data(data)

    waste_columns = [
        "food_waste_kg",
        "vegetable_waste_kg",
        "fruit_waste_kg"
    ]

    totals = {}

    for column in waste_columns:

        totals[column] = round(
            float(data[column].sum()), 2
        )

    total_waste = sum(totals.values())

    percentages = {}

    for category, quantity in totals.items():

        percentages[category] = round(
            (quantity / total_waste * 100)
            if total_waste > 0 else 0,
            2
        )

    return {
        "total_waste_kg": round(total_waste, 2),
        "category_quantities": totals,
        "category_percentages": percentages
    }


# ==========================================
# 4. FEED OPTIMIZATION RECOMMENDATIONS
# ==========================================

def optimize_feed(waste_data=None):

    try:

        if waste_data is None:
            data = load_waste_data()
        else:
            data = pd.DataFrame(waste_data)

        analysis = analyze_feedstock(data)

        quantities = analysis["category_quantities"]

        total_waste = analysis["total_waste_kg"]

        recommendations = []

        if total_waste == 0:

            recommendations.append(
                "No organic waste is available for feed preparation."
            )

        else:

            # Identify dominant feedstock
            highest_category = max(
                quantities,
                key=quantities.get
            )

            recommendations.append(
                f"{highest_category.replace('_kg', '').replace('_', ' ').title()} "
                f"is the largest available waste category."
            )

            # Feedstock preparation recommendations

            recommendations.append(
                "Segregate organic waste and remove plastic, metal, "
                "glass and other non-organic contaminants."
            )

            recommendations.append(
                "Maintain a consistent feedstock record and monitor "
                "daily quantity variations."
            )

            recommendations.append(
                "Check moisture content, total solids (TS), volatile "
                "solids (VS) and pH before finalizing the feed mixture."
            )

            recommendations.append(
                "Do not decide mixing ratios without validated "
                "feedstock composition and plant operating data."
            )

        return {
            "success": True,
            "total_available_waste_kg": total_waste,
            "feedstock_analysis": analysis,
            "recommendations": recommendations,
            "note": (
                "These are preliminary recommendations. "
                "Exact feed ratios require laboratory and "
                "biogas plant operating data."
            )
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


# ==========================================
# 5. RUN MODULE
# ==========================================

if __name__ == "__main__":

    try:

        data = load_waste_data()

        print("\nFEEDSTOCK DATASET")
        print(data)

        print("\nFEEDSTOCK ANALYSIS")
        print(analyze_feedstock(data))

        print("\nFEED OPTIMIZATION")
        print(optimize_feed(data))

    except Exception as error:

        print("Error:", error)
