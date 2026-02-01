import json
import sys

def extract_code_with_keyword(notebook_path, keyword):
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            nb = json.load(f)
        
        found = False
        for cell in nb['cells']:
            if cell['cell_type'] == 'code':
                source = "".join(cell['source'])
                if keyword in source:
                    print(f"--- Found code cell containing '{keyword}' ---")
                    print(source)
                    print("------------------------------------------------")
                    found = True
        
        if not found:
            print(f"No code cell containing '{keyword}' found.")

    except Exception as e:
        print(f"Error reading notebook: {e}")

if __name__ == "__main__":
    notebook_path = "e:/repos/shap_interaction/notebooks/forecasting_competitive_with_ground_thruth.ipynb"
    keyword = "ForecasterRecursiveMultiSeries"
    extract_code_with_keyword(notebook_path, keyword)
