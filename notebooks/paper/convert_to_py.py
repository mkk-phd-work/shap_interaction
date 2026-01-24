import json
import os

# Define absolute paths based on user's workspace
base_dir = r"e:\repos\shap_interaction\notebooks\paper"
notebook_filename = "m5_interaction_snap_categories.ipynb"
script_filename = "m5_interaction_snap_categories.py"

notebook_path = os.path.join(base_dir, notebook_filename)
script_path = os.path.join(base_dir, script_filename)

def convert_to_script(nb_path, py_path):
    if not os.path.exists(nb_path):
        print(f"Error: Notebook not found at {nb_path}")
        return

    try:
        with open(nb_path, 'r', encoding='utf-8') as f:
            nb = json.load(f)

        with open(py_path, 'w', encoding='utf-8') as f:
            # Write a header
            f.write(f"# %% [markdown]\n")
            f.write(f"# # Converted from {notebook_filename}\n")
            f.write("# \n")

            for cell in nb.get('cells', []):
                cell_type = cell.get('cell_type', '')
                source = cell.get('source', [])

                if isinstance(source, str):
                    source = [source] # Handle case where source is a single string

                if cell_type == 'markdown':
                    f.write("\n# %% [markdown]\n")
                    for line in source:
                        # Ensure we don't double-comment if it's already a comment
                        line_content = line.rstrip()
                        if line_content:
                             f.write("# " + line if not line.endswith('\n') else "# " + line)
                        else:
                             f.write("#\n")
                    f.write("\n")
                
                elif cell_type == 'code':
                    f.write("\n# %%\n")
                    for line in source:
                        f.write(line)
                    f.write("\n")

        print(f"Successfully converted '{notebook_filename}' to '{script_filename}'")
        print(f"Output path: {py_path}")

    except Exception as e:
        print(f"An error occurred during conversion: {e}")

if __name__ == "__main__":
    convert_to_script(notebook_path, script_path)
