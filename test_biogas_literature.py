import pandas as pd

from ai_ml.biogas_estimation import estimate_biogas

# Load existing waste quantity data
waste_data = pd.read_csv("ai_ml/data/waste_data.csv")

# Load the new literature-based reference data
reference_data = pd.read_csv(
    "ai_ml/data/biogas_reference_literature_testing.csv"
)

# Run biogas estimation
result = estimate_biogas(
    waste_data=waste_data,
    reference_data=reference_data
)

print("\n===== LITERATURE REFERENCE TEST =====")
print(result)