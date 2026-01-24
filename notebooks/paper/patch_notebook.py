import json
import pathlib

notebook_path = pathlib.Path('e:/repos/shap_interaction/notebooks/paper/m5_interaction_snap_categories.ipynb')

with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Find the cell to modify
target_cell = None
for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        source = "".join(cell['source'])
        if "Compute SNAP interactions for each state" in source and "snap_interaction_results = []" in source:
            target_cell = cell
            break

if target_cell:
    print("Found target cell.")
    
    new_source = [
        "# Compute SNAP interactions for each state\n",
        "print(\"Computing TreeSHAP-IQ interactions for each state (SNAP focus)...\\n\")\n",
        "\n",
        "# Check if results already exist to save time\n",
        "if SHAP_SNAP_PATH.exists():\n",
        "    print(f\"✓ Loading existing SNAP interactions from {SHAP_SNAP_PATH}...\")\n",
        "    snap_results_df = pd.read_pickle(SHAP_SNAP_PATH)\n",
        "    print(f\"  Loaded {len(snap_results_df)} interactions\")\n",
        "else:\n",
        "    snap_interaction_results = []\n",
        "    snap_features = ['snap_CA', 'snap_TX', 'snap_WI', 'any_snap']\n",
        "\n",
        "    for state, series_name in zip(TARGET_STATES, STATE_SERIES_NAMES):\n",
        "        print(f\"Computing interactions for {series_name}...\")\n",
        "        \n",
        "        # Find SNAP feature indices\n",
        "        snap_indices = [i for i, f in enumerate(feature_order) if f in snap_features]\n",
        "        print(f\"  SNAP feature indices: {snap_indices}, features: {[feature_order[i] for i in snap_indices]}\")\n",
        "        \n",
        "        df_state = state_food_data[state_food_data['state_id'] == state]\n",
        "        \n",
        "        # Sample instances with SNAP days\n",
        "        snap_dates = df_state[df_state[f'snap_{state}'] == 1]['date'].unique()\n",
        "        event_dates = df_state[df_state['has_event'] == 1]['date'].unique()\n",
        "        important_dates = np.union1d(snap_dates, event_dates)\n",
        "        \n",
        "        print(f\"  Found {len(snap_dates)} SNAP days, {len(event_dates)} event days, {len(important_dates)} total important dates\")\n",
        "        \n",
        "        # Filter to important dates\n",
        "        X_sample = X_train[X_train.index.isin(important_dates)]\n",
        "        \n",
        "        print(f\"  X_train shape: {X_train.shape}, X_sample shape: {X_sample.shape}\")\n",
        "        print(f\"  Sample series_id values: {X_sample['_level_skforecast'].unique()[:5] if len(X_sample) > 0 else 'No samples'}\")\n",
        "        \n",
        "        # Sample down if too large\n",
        "        if len(X_sample) > 100:\n",
        "            X_sample = X_sample.sample(n=100, random_state=42)\n",
        "        \n",
        "        print(f\"  Analyzing {len(X_sample)} SNAP/event instances...\")\n",
        "        \n",
        "        start_time = time.time()\n",
        "        \n",
        "        # Compute interactions - process ALL instances in the sample\n",
        "        count_processed = 0\n",
        "        for idx, (date, row) in enumerate(tqdm(X_sample.iterrows(), total=len(X_sample), desc=f\"  {series_name}\", leave=False)):\n",
        "            try:\n",
        "                instance_array = row[feature_order].values.flatten()\n",
        "                \n",
        "                # Get SHAP interactions\n",
        "                interaction_values = explainer.explain(instance_array)\n",
        "                interactions_dict = interaction_values.interactions\n",
        "                \n",
        "                # Extract SNAP interactions\n",
        "                for snap_idx in snap_indices:\n",
        "                    snap_feature = feature_order[snap_idx]\n",
        "                    \n",
        "                    # Find interactions with SNAP features\n",
        "                    for feature_pair, interaction_val in interactions_dict.items():\n",
        "                        if len(feature_pair) == 2 and snap_idx in feature_pair:\n",
        "                            other_idx = feature_pair[0] if feature_pair[1] == snap_idx else feature_pair[1]\n",
        "                            other_feature = feature_order[other_idx]\n",
        "                            \n",
        "                            snap_interaction_results.append({\n",
        "                                'state': state,\n",
        "                                'series_name': series_name,\n",
        "                                'date': date,\n",
        "                                'snap_feature': snap_feature,\n",
        "                                'other_feature': other_feature,\n",
        "                                'interaction_strength': abs(interaction_val),\n",
        "                                'signed_interaction': interaction_val\n",
        "                            })\n",
        "                \n",
        "                count_processed += 1\n",
        "            \n",
        "            except Exception as e:\n",
        "                print(f\"    Error processing instance at {date}: {str(e)}\")\n",
        "                continue\n",
        "        \n",
        "        elapsed = time.time() - start_time\n",
        "        state_interactions = len([r for r in snap_interaction_results if r['state'] == state])\n",
        "        print(f\"  ✓ Processed {count_processed} instances, computed {state_interactions} SNAP interactions in {elapsed:.1f}s\")\n",
        "\n",
        "    # Create results DataFrame\n",
        "    snap_results_df = pd.DataFrame(snap_interaction_results)\n",
        "    print(f\"\\n✓ Total SNAP interactions computed: {len(snap_results_df)}\")\n",
        "    \n",
        "    # Save results\n",
        "    print(f\"Saving new results to {SHAP_SNAP_PATH}...\")\n",
        "    snap_results_df.to_pickle(SHAP_SNAP_PATH)\n",
        "    print(f\"  ✓ Saved {len(snap_results_df)} interactions\")\n",
        "\n",
        "if len(snap_results_df) > 0:\n",
        "    print(f\"\\nTop 10 strongest SNAP interactions:\")\n",
        "    print(snap_results_df.nlargest(10, 'interaction_strength')[['state', 'snap_feature', 'other_feature', 'interaction_strength']])\n",
        "else:\n",
        "    print(\"\\n⚠ WARNING: No SNAP interactions found! Check data and feature indices.\")\n"
    ]
    
    target_cell['source'] = new_source
    
    with open(notebook_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1)
    
    print("Notebook updated successfully.")

else:
    print("Target cell not found!")
