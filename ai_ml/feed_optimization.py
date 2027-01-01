
import os
import numpy as np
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
# 2. VALIDATE WASTE DATA
# ==========================================

def validate_waste_data(data):

    if isinstance(data, dict):
        data = pd.DataFrame([data]) if all(
            np.isscalar(value) for value in data.values()
        ) else pd.DataFrame(data)

    elif not isinstance(data, pd.DataFrame):
        raise ValueError("Waste data must be a DataFrame or dictionary.")

    data = data.copy()

    waste_columns = [
        "food_waste_kg",
        "vegetable_waste_kg",
        "fruit_waste_kg"
    ]

    for column in waste_columns:

        if column not in data.columns:
            raise ValueError(f"Missing column: {column}")

        data[column] = pd.to_numeric(data[column], errors="coerce")

    if data.empty:
        raise ValueError("No waste records available.")

    if data[waste_columns].isnull().any().any():
        raise ValueError("Missing or invalid waste quantities found.")

    if not np.isfinite(data[waste_columns].to_numpy()).all():
        raise ValueError("Infinite waste values found.")

    if (data[waste_columns] < 0).any().any():
        raise ValueError("Waste quantity cannot be negative.")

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
        totals[column] = round(float(data[column].sum()), 2)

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
# 4. VALIDATE PLANT PARAMETERS
# ==========================================

def validate_plant_parameters(plant_parameters):

    if plant_parameters is None:
        return {}

    if not isinstance(plant_parameters, dict):
        raise ValueError("Plant parameters must be a dictionary.")

    validated = {}

    allowed_parameters = {
        "ph": (0, 14),
        "temperature_c": (0, 100),
        "moisture_percent": (0, 100)
    }

    for parameter, value in plant_parameters.items():

        if parameter not in allowed_parameters:
            raise ValueError(f"Unsupported plant parameter: {parameter}")

        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid value for {parameter}.")

        if not np.isfinite(value):
            raise ValueError(f"Infinite value for {parameter}.")

        minimum, maximum = allowed_parameters[parameter]

        if not minimum <= value <= maximum:
            raise ValueError(f"{parameter} is outside its valid range.")

        validated[parameter] = value

    return validated


# ==========================================
# 5. FEED OPTIMIZATION
# ==========================================

def optimize_feed(waste_data=None, plant_parameters=None):

    try:

        if waste_data is None:
            data = load_waste_data()
        else:
            data = waste_data

        analysis = analyze_feedstock(data)

        plant_parameters = validate_plant_parameters(
            plant_parameters
        )

        quantities = analysis["category_quantities"]
        percentages = analysis["category_percentages"]

        total_waste = analysis["total_waste_kg"]

        recommendations = []

        # ----------------------------------
        # Waste availability analysis
        # ----------------------------------

        if total_waste == 0:

            recommendations.append(
                "No organic waste is available for feed preparation."
            )

        else:

            highest_category = max(quantities, key=quantities.get)

            recommendations.append(
                f"{highest_category.replace('_kg', '').replace('_', ' ').title()} "
                "is the largest available waste category."
            )

            recommendations.append(
                "Segregate organic waste and remove plastic, metal, "
                "glass and other non-organic contaminants."
            )

            recommendations.append(
                "Maintain consistent feedstock records and monitor "
                "daily waste quantity variations."
            )

            recommendations.append(
                "Measure total solids (TS), volatile solids (VS), "
                "moisture and pH before finalizing the feed mixture."
            )

        # ----------------------------------
        # Plant parameter analysis
        # ----------------------------------

        parameter_analysis = {}

        if "ph" in plant_parameters:

            ph = plant_parameters["ph"]

            parameter_analysis["ph"] = ph

            if ph < 6.5:
                recommendations.append(
                    "Measured pH is below 6.5. Investigate possible "
                    "acidification and check the plant's operating "
                    "specification before changing the feed."
                )

            elif ph > 8.0:
                recommendations.append(
                    "Measured pH is above 8.0. Monitor process stability "
                    "and check the plant's operating specification."
                )

            else:
                recommendations.append(
                    "Measured pH is within the preliminary screening "
                    "range of 6.5 to 8.0. Continue monitoring."
                )

        if "temperature_c" in plant_parameters:

            parameter_analysis["temperature_c"] = (
                plant_parameters["temperature_c"]
            )

            recommendations.append(
                "Temperature recorded. Compare it with the intended "
                "mesophilic or thermophilic operating range of the plant."
            )

        if "moisture_percent" in plant_parameters:

            parameter_analysis["moisture_percent"] = (
                plant_parameters["moisture_percent"]
            )

            recommendations.append(
                "Moisture recorded. Compare it with the plant's "
                "design specifications and required feed consistency."
            )

        if not plant_parameters:

            recommendations.append(
                "Plant parameters were not supplied. Provide measured "
                "pH, temperature and moisture for further assessment."
            )

        # ----------------------------------
        # Final result
        # ----------------------------------

        return {
            "success": True,
            "total_available_waste_kg": total_waste,
            "feedstock_analysis": analysis,
            "plant_parameters": parameter_analysis,
            "recommendations": recommendations,
            "note": (
                "These are preliminary rule-based recommendations, "
                "not an optimized mixing ratio. Final feed decisions "
                "require laboratory results and plant operating data."
            )
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


# ==========================================
# 6. RUN MODULE
# ==========================================

if __name__ == "__main__":

    try:

        data = load_waste_data()

        print("\nFEEDSTOCK DATASET")
        print(data)

        print("\nFEEDSTOCK ANALYSIS")
        print(analyze_feedstock(data))

        print("\nFEED OPTIMIZATION")

        result = optimize_feed(
            data,
            plant_parameters={
                "ph": 7.2,
                "temperature_c": 35,
                "moisture_percent": 85
            }
        )

        print(result)

    except Exception as error:

        print("Error:", error)
