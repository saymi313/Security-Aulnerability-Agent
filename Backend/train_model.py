"""
Training script for Security Vulnerability Model
"""
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
from pathlib import Path
import logging
from models.vulnerability_model import VulnerabilityModel
from utils.data_preprocessing import VulnerabilityDataset
from config import MODEL_CONFIG, MODELS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VulnerabilityDatasetWrapper(Dataset):
    """PyTorch Dataset wrapper for vulnerability data"""
    
    def __init__(self, features, labels):
        self.features = torch.FloatTensor(features)
        self.labels = torch.LongTensor(labels)
    
    def __len__(self):
        return len(self.labels)
    
    def __getitem__(self, idx):
        return self.features[idx], self.labels[idx]


def train_model(
    train_data_path: str,
    val_data_path: str = None,
    epochs: int = None,
    batch_size: int = None,
    learning_rate: float = None,
    save_path: str = None
):
    """
    Train the vulnerability detection model
    
    Args:
        train_data_path: Path to training data CSV/JSON
        val_data_path: Path to validation data (optional)
        epochs: Number of training epochs
        batch_size: Batch size for training
        learning_rate: Learning rate for optimizer
        save_path: Path to save trained model
    """
    # Use config defaults if not provided
    epochs = epochs or MODEL_CONFIG["epochs"]
    batch_size = batch_size or MODEL_CONFIG["batch_size"]
    learning_rate = learning_rate or MODEL_CONFIG["learning_rate"]
    save_path = save_path or str(MODELS_DIR / "vulnerability_model.pt")
    
    # Load data
    logger.info(f"Loading training data from {train_data_path}")
    dataset_handler = VulnerabilityDataset()
    train_df = dataset_handler.load_data(train_data_path)
    
    # Prepare features
    X_train, y_train = dataset_handler.prepare_features(train_df)
    
    # Create data loaders
    train_dataset = VulnerabilityDatasetWrapper(X_train, y_train)
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    
    # Initialize model
    logger.info("Initializing model...")
    model = VulnerabilityModel(config=MODEL_CONFIG)
    model.model.train()
    
    # Setup training
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.model.parameters(), lr=learning_rate)
    
    device = model.device
    logger.info(f"Training on device: {device}")
    
    # Training loop
    logger.info(f"Starting training for {epochs} epochs...")
    for epoch in range(epochs):
        total_loss = 0
        correct = 0
        total = 0
        
        for batch_features, batch_labels in train_loader:
            batch_features = batch_features.to(device)
            batch_labels = batch_labels.to(device)
            
            # Forward pass
            optimizer.zero_grad()
            outputs = model.model(features=batch_features)
            loss = criterion(outputs, batch_labels)
            
            # Backward pass
            loss.backward()
            optimizer.step()
            
            # Statistics
            total_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += batch_labels.size(0)
            correct += (predicted == batch_labels).sum().item()
        
        accuracy = 100 * correct / total
        avg_loss = total_loss / len(train_loader)
        
        logger.info(f"Epoch [{epoch+1}/{epochs}] - Loss: {avg_loss:.4f}, Accuracy: {accuracy:.2f}%")
    
    # Save model
    logger.info(f"Saving model to {save_path}")
    model.save_model(save_path)
    logger.info("Training completed!")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Train Security Vulnerability Model")
    parser.add_argument("--train-data", type=str, required=True, help="Path to training data")
    parser.add_argument("--val-data", type=str, help="Path to validation data")
    parser.add_argument("--epochs", type=int, help="Number of epochs")
    parser.add_argument("--batch-size", type=int, help="Batch size")
    parser.add_argument("--learning-rate", type=float, help="Learning rate")
    parser.add_argument("--save-path", type=str, help="Path to save model")
    
    args = parser.parse_args()
    
    train_model(
        train_data_path=args.train_data,
        val_data_path=args.val_data,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        save_path=args.save_path
    )

