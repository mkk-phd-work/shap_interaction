
import json

nb_path = "e:/repos/shap_interaction/notebooks/forecasting_competitive_with_ground_thruth.ipynb"

try:
    with open(nb_path, "r", encoding="utf-8") as f:
        nb = json.load(f)

    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] == "code":
            source = "".join(cell["source"])
            if "ForecasterRecursiveMultiSeries" in source:
                print(f"--- Cell {i} ---")
                print(source[:500]) # First 500 chars
                print("...")
                
except Exception as e:
    print(f"Error: {e}")
