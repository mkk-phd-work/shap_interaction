import json
import sys

def extract_outputs(notebook_path):
    print(f"Extracting outputs from {notebook_path}...")
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            nb = json.load(f)
        
        for i, cell in enumerate(nb['cells']):
            if cell.get('outputs'):
                print(f"\n--- Cell {i} Output ---")
                for output in cell['outputs']:
                    if output['output_type'] == 'stream':
                        print("".join(output['text']))
                    elif output['output_type'] == 'execute_result':
                        data = output.get('data', {})
                        if 'text/plain' in data:
                            print("".join(data['text/plain']))
                print("---------------------")

    except Exception as e:
        print(f"Error reading notebook: {e}")

if __name__ == "__main__":
    extract_outputs("e:/repos/shap_interaction/notebooks/interaction_fidelity_analysis.ipynb")
