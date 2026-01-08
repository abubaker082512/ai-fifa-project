import os
import pandas as pd

def preprocess_data(input_dir, output_dir):
    """
    Preprocess raw data for the FIFA AI model.

    Args:
        input_dir (str): Path to the directory containing raw data.
        output_dir (str): Path to the directory for saving processed data.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for filename in os.listdir(input_dir):
        if filename.endswith(".csv"):
            file_path = os.path.join(input_dir, filename)
            data = pd.read_csv(file_path)

            # Example preprocessing steps:
            data = data.dropna()  # Remove missing values
            data = data[data['play_time'] > 0]  # Filter invalid play times

            output_path = os.path.join(output_dir, filename)
            data.to_csv(output_path, index=False)

if __name__ == "__main__":
    input_directory = "data/raw/"
    output_directory = "data/processed/"
    preprocess_data(input_directory, output_directory)
