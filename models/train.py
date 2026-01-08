import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import numpy as np
import argparse

class FIFAData(Dataset):
    """
    Custom dataset for FIFA gameplay data.
    """
    def __init__(self, data_path):
        self.data = np.load(data_path)
        self.features = self.data['features']
        self.labels = self.data['labels']

    def __len__(self):
        return len(self.features)

    def __getitem__(self, idx):
        return torch.tensor(self.features[idx], dtype=torch.float32), torch.tensor(self.labels[idx], dtype=torch.long)

class NeuralNetwork(nn.Module):
    """
    Neural network architecture for the FIFA AI model.
    """
    def __init__(self, input_size, hidden_size, output_size):
        super(NeuralNetwork, self).__init__()
        self.model = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Linear(hidden_size, output_size)
            # Softmax removed - CrossEntropyLoss applies it internally
        )

    def forward(self, x):
        return self.model(x)

def train_model(data_path, epochs, batch_size, learning_rate, model_save_path):
    """
    Train the FIFA AI model.

    Args:
        data_path (str): Path to the preprocessed training data.
        epochs (int): Number of training epochs.
        batch_size (int): Batch size for training.
        learning_rate (float): Learning rate for the optimizer.
        model_save_path (str): Path to save the trained model.
    """
    dataset = FIFAData(data_path)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    input_size = dataset.features.shape[1]
    output_size = dataset.labels.shape[1]
    model = NeuralNetwork(input_size=input_size, hidden_size=128, output_size=output_size)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model.to(device)

    for epoch in range(epochs):
        epoch_loss = 0
        model.train()
        for features, labels in dataloader:
            features, labels = features.to(device), labels.to(device)

            optimizer.zero_grad()
            predictions = model(features)
            loss = criterion(predictions, labels)
            loss.backward()
            optimizer.step()

            epoch_loss += loss.item()

        print(f"Epoch [{epoch+1}/{epochs}], Loss: {epoch_loss:.4f}")

    torch.save(model.state_dict(), model_save_path)
    print(f"Model saved to {model_save_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the FIFA AI model.")
    parser.add_argument("--data_path", type=str, default="data/processed/training_data.npz", help="Path to the training data.")
    parser.add_argument("--epochs", type=int, default=50, help="Number of epochs for training.")
    parser.add_argument("--batch_size", type=int, default=32, help="Batch size for training.")
    parser.add_argument("--learning_rate", type=float, default=0.001, help="Learning rate for the optimizer.")
    parser.add_argument("--model_save_path", type=str, default="models/trained_model.pt", help="Path to save the trained model.")

    args = parser.parse_args()

    train_model(
        data_path=args.data_path,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        model_save_path=args.model_save_path
    )
