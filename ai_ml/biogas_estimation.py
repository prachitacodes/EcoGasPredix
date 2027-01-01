
import os
import numpy as np
import pandas as pd

# =====================================
# 1. FILE PATHS
# =====================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

WASTE_FILE = os.path.join(BASE_DIR, "data", "waste_data.csv")

REFERENCE_FILE = os.path.join(BASE_DIR, "data", "biogas_reference.csv")


# =====================================
# 2. LOAD WASTE DATA
# =====================================

def load_waste_data():

    if not os.path.exists(WASTE_FILE):
        raise FileNotFoundError("waste_data.csv not found")

    return pd.read_csv(WASTE_FILE)


# =====================================
# 3. LOAD REFERENCE DATA
# =====================================

def load_reference_data():

    if not os.path.exists(REFERENCE_FILE):
        raise FileNotFoundError("biogas_reference.csv not found")

    return pd.read_csv(REFERENCE_FILE)


# =====================================
# 4. VALIDATE WASTE DATA
# =====================================

def validate_waste_data(data):

    data = data.copy()

    columns = [
        "food_waste_kg",
        "vegetable_waste_kg",
        "fruit_waste_kg"
    ]

    for column in columns:

        if column not in data.columns:
            raise ValueError(f"Missing column: {column}")

        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    if data[columns].isnull().any().any():
        raise ValueError("Invalid waste data")

    if not np.isfinite(data[columns].to_numpy()).all():
        raise ValueError("Infinite waste values found")

    if (data[columns] < 0).any().any():
        raise ValueError("Negative waste quantity found")

    return data


# =====================================
# 5. PREPARE REFERENCE DATA
# =====================================

def prepare_reference_data(reference_data):

    # Support pandas DataFrame
    if isinstance(reference_data, pd.DataFrame):

        reference_data = reference_data.copy()

    # Support dictionary input
    elif isinstance(reference_data, dict):

        reference_data = pd.DataFrame.from_dict(
            reference_data,
            orient="index"
        )

        reference_data.index.name = "waste_type"

        reference_data = reference_data.reset_index()

    else:

        raise ValueError(
            "Reference data must be a pandas DataFrame "
            "or a dictionary."
        )

    required_columns = [
        "waste_type",
        "ts_fraction",
        "vs_fraction",
        "bmp_ml_ch4_g_vs"
    ]

    for column in required_columns:

        if column not in reference_data.columns:
            raise ValueError(
                f"Missing reference column: {column}"
            )

    reference_data["waste_type"] = (
        reference_data["waste_type"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    if reference_data["waste_type"].duplicated().any():
        raise ValueError("Duplicate reference categories found")

    numeric_columns = [
        "ts_fraction",
        "vs_fraction",
        "bmp_ml_ch4_g_vs"
    ]

    for column in numeric_columns:

        reference_data[column] = pd.to_numeric(
            reference_data[column],
            errors="coerce"
        )

    return reference_data


# =====================================
# 6. ESTIMATE BIOGAS POTENTIAL
# =====================================

def estimate_biogas(waste_data=None, reference_data=None):

    try:

        if waste_data is None:
            waste_data = load_waste_data()

        if reference_data is None:
            reference_data = load_reference_data()

        waste_data = validate_waste_data(waste_data)

        if waste_data.empty:

            raise ValueError(
                "No waste records available for estimation."
            )

        reference_data = prepare_reference_data(
            reference_data
        )

        categories = {
            "food_waste": "food_waste_kg",
            "vegetable_waste": "vegetable_waste_kg",
            "fruit_waste": "fruit_waste_kg"
        }

        quantities = {
            category: float(waste_data[column].sum())
            for category, column in categories.items()
        }

        reference_lookup = (
            reference_data.set_index("waste_type").to_dict("index")
        )

        missing = []

        # Validate reference values
        for category, quantity in quantities.items():

            if quantity == 0:
                continue

            reference = reference_lookup.get(category)

            if reference is None:
                missing.append(category)
                continue

            values = [
                reference.get("ts_fraction"),
                reference.get("vs_fraction"),
                reference.get("bmp_ml_ch4_g_vs")
            ]

            if any(pd.isna(value) for value in values):

                missing.append(category)
                continue

            ts, vs, bmp = map(float, values)

            if not np.isfinite([ts, vs, bmp]).all():
                raise ValueError(
                    f"Infinite reference value found for {category}"
                )

            if not (0 < ts <= 1):
                raise ValueError(f"Invalid TS for {category}")

            if not (0 < vs <= 1):
                raise ValueError(f"Invalid VS for {category}")

            if bmp <= 0:
                raise ValueError(f"Invalid BMP for {category}")

        if missing:

            return {
                "success": False,
                "status": "reference_data_required",
                "message": (
                    "Verified scientific reference values "
                    "are required before estimation."
                ),
                "missing_references": missing
            }

        # Calculate methane potential
        category_results = {}

        total_methane_litres = 0

        for category, quantity in quantities.items():

            if quantity == 0:
                continue

            reference = reference_lookup[category]

            ts = float(reference["ts_fraction"])

            vs = float(reference["vs_fraction"])

            bmp = float(reference["bmp_ml_ch4_g_vs"])

            # Theoretical methane potential in litres
            methane_litres = quantity * ts * vs * bmp

            total_methane_litres += methane_litres

            category_results[category] = {
                "waste_quantity_kg": round(quantity, 2),

                "methane_potential_litres": round(
                    methane_litres, 2
                ),

                "methane_potential_m3": round(
                    methane_litres / 1000, 4
                )
            }

        return {
            "success": True,

            "total_waste_kg": round(
                sum(quantities.values()), 2
            ),

            "total_methane_potential_litres": round(
                total_methane_litres, 2
            ),

            "total_methane_potential_m3": round(
                total_methane_litres / 1000, 4
            ),

            "category_results": category_results,

            "note": (
                "This is theoretical methane potential, "
                "not actual biogas production."
            )
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


# =====================================
# 7. RUN MODULE
# =====================================

if __name__ == "__main__":

    print("BIOGAS ESTIMATION MODULE STARTED")

    result = estimate_biogas()

    print("\nBIOGAS ESTIMATION RESULT:")

    print(result)
