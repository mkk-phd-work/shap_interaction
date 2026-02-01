import json
import sys

def search_notebook(notebook_path):
    print(f"Reading {notebook_path}...")
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            nb = json.load(f)
        
        print(f"Notebook has {len(nb.get('cells', []))} cells.")
        
        keywords = ["ForecasterRecursiveMultiSeries", "LGBMRegressor"]
        
        for i, cell in enumerate(nb['cells']):
            if cell['cell_type'] == 'code':
                source_lines = cell['source']
                source_text = "".join(source_lines)
                
                # Check for keywords
                found = False
                for kw in keywords:
                    if kw in source_text:
                        found = True
                        break
                
                if found:
                    print(f"\n--- Found relevant code in Cell {i} ---")
                    print(source_text)
                    print("------------------------------------------")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    search_notebook("e:/repos/shap_interaction/notebooks/forecasting_competitive_with_ground_thruth.ipynb")
