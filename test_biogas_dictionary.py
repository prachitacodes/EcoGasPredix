import pandas as pd
from ai_ml.biogas_estimation import estimate_biogas

waste_data = pd.read_csv("ai_ml/data/waste_data.csv")

reference_data = {
    "food_waste": {
        "ts_fraction": 0.20,
        "vs_fraction": 0.85,
        "bmp_ml_ch4_g_vs": 400
    },
    "vegetable_waste": {
        "ts_fraction": 0.129,
        "vs_fraction": 0.938,
        "bmp_ml_ch4_g_vs": 300
    },
    "fruit_waste": {
        "ts_fraction": 0.129,
        "vs_fraction": 0.938,
        "bmp_ml_ch4_g_vs": 300
    }
}

result = estimate_biogas(
    waste_data=waste_data,
    reference_data=reference_data
)

print("DICTIONARY INPUT TEST:")
print(result)