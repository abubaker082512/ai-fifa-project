"""
CSV to NPZ Converter
Converts preprocessed CSV files into NPZ format compatible with train.py
This bridges the gap between preprocess.py output and train.py input.
"""

import os
import pandas as pd
import numpy as np
import argparse
import sys

# Import feature schema
try:
    from feature_schema import FEATURE_VECTOR_SIZE, NUM_ACTIONS, ACTION_SPACE
except ImportError:
    print("ERROR: feature_schema.py not found. Make sure it's in the same directory.")
    sys.exit(1)

def csv_to_npz(input_dir, output_file, feature_columns=None, label_column='action'):
    """
    Convert CSV files to NPZ format for training.
    
    Args:
        input_dir (str): Directory containing preprocessed CSV files
        output_file (str): Output NPZ file path
        feature_columns (list): List of column names to use as features (None = auto-detect)
        label_column (str): Column name containing action labels
    """
    print("=" * 60)
    print("CSV to NPZ Converter")
    print("=" * 60)
    print(f"Input directory: {input_dir}")
    print(f"Output file: {output_file}")
    print(f"Label column: {label_column}")
    print()
    
    # Check if input directory exists
    if not os.path.exists(input_dir):
        raise ValueError(f"Input directory does not exist: {input_dir}")
    
    # Collect all CSV files
    csv_files = [f for f in os.listdir(input_dir) if f.endswith('.csv')]
    
    if not csv_files:
        raise ValueError(f"No CSV files found in {input_dir}")
    
    print(f"Found {len(csv_files)} CSV files:")
    for f in csv_files:
        print(f"  - {f}")
    print()
    
    # Load and combine all CSV files
    all_data = []
    for filename in csv_files:
        file_path = os.path.join(input_dir, filename)
        print(f"Loading {filename}...")
        try:
            data = pd.read_csv(file_path)
            print(f"  Rows: {len(data)}, Columns: {len(data.columns)}")
            all_data.append(data)
        except Exception as e:
            print(f"  ERROR loading {filename}: {e}")
            continue
    
    if not all_data:
        raise ValueError("No data could be loaded from CSV files")
    
    # Combine all dataframes
    print("\nCombining data...")
    combined_data = pd.concat(all_data, ignore_index=True)
    print(f"Total samples: {len(combined_data)}")
    print(f"Total columns: {len(combined_data.columns)}")
    print(f"Columns: {list(combined_data.columns)}")
    print()
    
    # Auto-detect feature columns if not specified
    if feature_columns is None:
        # Exclude label column and common metadata columns
        exclude_cols = [label_column, 'play_time', 'player_id', 'match_id', 'timestamp', 'game_id']
        feature_columns = [col for col in combined_data.columns if col not in exclude_cols]
        print(f"Auto-detected {len(feature_columns)} feature columns")
    
    print(f"\nFeature columns ({len(feature_columns)}):")
    for i, col in enumerate(feature_columns):
        print(f"  {i}: {col}")
    print()
    
    # Validate label column exists
    if label_column not in combined_data.columns:
        raise ValueError(f"Label column '{label_column}' not found in CSV. Available: {list(combined_data.columns)}")
    
    # Extract features
    print("Extracting features...")
    try:
        features = combined_data[feature_columns].values.astype(np.float32)
        print(f"Features shape: {features.shape}")
    except Exception as e:
        raise ValueError(f"Error extracting features: {e}")
    
    # Adjust feature vector size to match schema
    if features.shape[1] != FEATURE_VECTOR_SIZE:
        print(f"\nWARNING: Feature count ({features.shape[1]}) doesn't match schema ({FEATURE_VECTOR_SIZE})")
        
        if features.shape[1] < FEATURE_VECTOR_SIZE:
            print(f"Padding with {FEATURE_VECTOR_SIZE - features.shape[1]} zeros...")
            padding = np.zeros((features.shape[0], FEATURE_VECTOR_SIZE - features.shape[1]), dtype=np.float32)
            features = np.hstack([features, padding])
        else:
            print(f"Truncating to {FEATURE_VECTOR_SIZE} features...")
            features = features[:, :FEATURE_VECTOR_SIZE]
        
        print(f"Adjusted features shape: {features.shape}")
    
    # Extract and encode labels
    print("\nExtracting labels...")
    label_data = combined_data[label_column]
    
    # Create reverse mapping (action name -> ID)
    reverse_action_space = {v: k for k, v in ACTION_SPACE.items()}
    
    # Convert labels to integers
    labels = []
    unknown_labels = set()
    
    for label in label_data:
        if label in reverse_action_space:
            labels.append(reverse_action_space[label])
        else:
            # Unknown label - default to 0 (pass)
            labels.append(0)
            unknown_labels.add(label)
    
    labels = np.array(labels, dtype=np.int64)
    
    if unknown_labels:
        print(f"WARNING: Found {len(unknown_labels)} unknown labels (mapped to 0): {unknown_labels}")
    
    # Label statistics
    unique_labels, counts = np.unique(labels, return_counts=True)
    print(f"\nLabel distribution:")
    for label_id, count in zip(unique_labels, counts):
        action_name = ACTION_SPACE.get(label_id, 'unknown')
        percentage = (count / len(labels)) * 100
        print(f"  {label_id} ({action_name}): {count} ({percentage:.1f}%)")
    
    # Validate data
    print("\nValidating data...")
    if len(features) != len(labels):
        raise ValueError(f"Feature count ({len(features)}) doesn't match label count ({len(labels)})")
    
    if np.any(np.isnan(features)):
        print("WARNING: NaN values found in features, replacing with 0")
        features = np.nan_to_num(features, 0.0)
    
    if np.any(np.isinf(features)):
        print("WARNING: Inf values found in features, replacing with 0")
        features = np.nan_to_num(features, 0.0)
    
    # Create output directory if needed
    output_dir = os.path.dirname(output_file)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created output directory: {output_dir}")
    
    # Save as NPZ
    print(f"\nSaving to {output_file}...")
    np.savez(output_file, features=features, labels=labels)
    
    # Verify saved file
    print("Verifying saved file...")
    loaded = np.load(output_file)
    assert 'features' in loaded, "features key missing"
    assert 'labels' in loaded, "labels key missing"
    assert loaded['features'].shape == features.shape, "features shape mismatch"
    assert loaded['labels'].shape == labels.shape, "labels shape mismatch"
    
    print("\n" + "=" * 60)
    print("✓ SUCCESS")
    print("=" * 60)
    print(f"Output file: {output_file}")
    print(f"Features shape: {features.shape}")
    print(f"Labels shape: {labels.shape}")
    print(f"Feature vector size: {FEATURE_VECTOR_SIZE}")
    print(f"Number of actions: {NUM_ACTIONS}")
    print(f"Total samples: {len(features)}")
    print("=" * 60)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Convert CSV files to NPZ format for training",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
  python csv_to_npz.py
  python csv_to_npz.py --input_dir data/preprocessed --output_file data/processed/training_data.npz
  python csv_to_npz.py --label_column action_type
        """
    )
    
    parser.add_argument("--input_dir", type=str, default="data/preprocessed/", 
                        help="Directory containing preprocessed CSV files")
    parser.add_argument("--output_file", type=str, default="data/processed/training_data.npz",
                        help="Output NPZ file path")
    parser.add_argument("--label_column", type=str, default="action",
                        help="Name of the label column in CSV")
    
    args = parser.parse_args()
    
    try:
        csv_to_npz(args.input_dir, args.output_file, label_column=args.label_column)
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        sys.exit(1)
