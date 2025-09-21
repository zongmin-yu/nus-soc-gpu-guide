#!/usr/bin/env python3
"""
Machine Learning Training Template
Compatible with YAML conda environments on NUS SoC GPU cluster

Usage:
1. Customize the model architecture and data loading
2. Adjust hyperparameters in the config section
3. Run via: python train.py
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.datasets import make_classification
from sklearn.metrics import classification_report, confusion_matrix
import os
import time
from tqdm import tqdm

# ===== CONFIGURATION =====
CONFIG = {
    'batch_size': 64,
    'learning_rate': 0.001,
    'num_epochs': 50,
    'hidden_size': 128,
    'dropout_rate': 0.3,
    'save_model': True,
    'plot_results': True
}

class MLModel(nn.Module):
    """Simple neural network for classification"""
    
    def __init__(self, input_size, hidden_size=128, num_classes=2, dropout_rate=0.3):
        super(MLModel, self).__init__()
        self.network = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Dropout(dropout_rate),
            nn.Linear(hidden_size, hidden_size // 2),
            nn.ReLU(),
            nn.Dropout(dropout_rate),
            nn.Linear(hidden_size // 2, num_classes)
        )
        
    def forward(self, x):
        return self.network(x)

def create_data(n_samples=10000, n_features=20, n_classes=2):
    """Create synthetic dataset"""
    print("Creating synthetic dataset...")
    X, y = make_classification(
        n_samples=n_samples,
        n_features=n_features,
        n_classes=n_classes,
        n_redundant=0,
        random_state=42
    )
    return X, y

def prepare_data(X, y, device, train_ratio=0.8, batch_size=64):
    """Prepare data loaders"""
    # Convert to tensors
    X_tensor = torch.FloatTensor(X).to(device)
    y_tensor = torch.LongTensor(y).to(device)
    
    # Create dataset
    dataset = TensorDataset(X_tensor, y_tensor)
    
    # Split train/val
    train_size = int(train_ratio * len(dataset))
    val_size = len(dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(
        dataset, [train_size, val_size]
    )
    
    # Create data loaders
    train_loader = DataLoader(
        train_dataset, 
        batch_size=batch_size, 
        shuffle=True,
        num_workers=2,
        pin_memory=True
    )
    val_loader = DataLoader(
        val_dataset, 
        batch_size=batch_size, 
        shuffle=False,
        num_workers=2,
        pin_memory=True
    )
    
    return train_loader, val_loader

def train_epoch(model, train_loader, criterion, optimizer, device):
    """Train for one epoch"""
    model.train()
    total_loss = 0.0
    correct = 0
    total = 0
    
    for batch_idx, (data, targets) in enumerate(train_loader):
        data, targets = data.to(device), targets.to(device)
        
        optimizer.zero_grad()
        outputs = model(data)
        loss = criterion(outputs, targets)
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
        _, predicted = torch.max(outputs.data, 1)
        total += targets.size(0)
        correct += (predicted == targets).sum().item()
    
    avg_loss = total_loss / len(train_loader)
    accuracy = 100 * correct / total
    return avg_loss, accuracy

def validate(model, val_loader, criterion, device):
    """Validate model"""
    model.eval()
    total_loss = 0.0
    correct = 0
    total = 0
    
    with torch.no_grad():
        for data, targets in val_loader:
            data, targets = data.to(device), targets.to(device)
            outputs = model(data)
            loss = criterion(outputs, targets)
            
            total_loss += loss.item()
            _, predicted = torch.max(outputs, 1)
            total += targets.size(0)
            correct += (predicted == targets).sum().item()
    
    avg_loss = total_loss / len(val_loader)
    accuracy = 100 * correct / total
    return avg_loss, accuracy

def plot_training_history(train_losses, val_losses, train_accs, val_accs, save_path='/tmp'):
    """Plot and save training curves"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))
    
    # Loss plot
    epochs = range(1, len(train_losses) + 1)
    ax1.plot(epochs, train_losses, 'b-', label='Training Loss')
    ax1.plot(epochs, val_losses, 'r-', label='Validation Loss')
    ax1.set_title('Training and Validation Loss')
    ax1.set_xlabel('Epoch')
    ax1.set_ylabel('Loss')
    ax1.legend()
    ax1.grid(True)
    
    # Accuracy plot
    ax2.plot(epochs, train_accs, 'b-', label='Training Accuracy')
    ax2.plot(epochs, val_accs, 'r-', label='Validation Accuracy')
    ax2.set_title('Training and Validation Accuracy')
    ax2.set_xlabel('Epoch')
    ax2.set_ylabel('Accuracy (%)')
    ax2.legend()
    ax2.grid(True)
    
    plt.tight_layout()
    plt.savefig(f'{save_path}/training_curves.png', dpi=150, bbox_inches='tight')
    print(f"Training curves saved to {save_path}/training_curves.png")

def main():
    print("=== ML Training Started ===")
    print(f"PyTorch version: {torch.__version__}")
    
    # Device setup
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    if device.type == 'cuda':
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f}GB")
        # Enable optimizations
        torch.backends.cudnn.benchmark = True
    
    # Create data
    X, y = create_data()
    train_loader, val_loader = prepare_data(
        X, y, device, 
        batch_size=CONFIG['batch_size']
    )
    print(f"Dataset: {X.shape[0]} samples, {X.shape[1]} features")
    
    # Initialize model
    model = MLModel(
        input_size=X.shape[1],
        hidden_size=CONFIG['hidden_size'],
        num_classes=len(np.unique(y)),
        dropout_rate=CONFIG['dropout_rate']
    ).to(device)
    
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=CONFIG['learning_rate'])
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=20, gamma=0.5)
    
    print(f"Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Training loop
    print("\n=== Training ===")
    train_losses, val_losses = [], []
    train_accs, val_accs = [], []
    best_val_acc = 0
    
    start_time = time.time()
    
    for epoch in tqdm(range(CONFIG['num_epochs']), desc="Training"):
        # Train
        train_loss, train_acc = train_epoch(
            model, train_loader, criterion, optimizer, device
        )
        
        # Validate
        val_loss, val_acc = validate(model, val_loader, criterion, device)
        
        # Update scheduler
        scheduler.step()
        
        # Record metrics
        train_losses.append(train_loss)
        val_losses.append(val_loss)
        train_accs.append(train_acc)
        val_accs.append(val_acc)
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            if CONFIG['save_model']:
                torch.save({
                    'model_state_dict': model.state_dict(),
                    'optimizer_state_dict': optimizer.state_dict(),
                    'epoch': epoch,
                    'val_acc': val_acc,
                    'config': CONFIG
                }, '/tmp/best_model.pth')
        
        # Print progress every 10 epochs
        if (epoch + 1) % 10 == 0:
            print(f'Epoch [{epoch+1}/{CONFIG["num_epochs"]}]')
            print(f'  Train: Loss={train_loss:.4f}, Acc={train_acc:.2f}%')
            print(f'  Val:   Loss={val_loss:.4f}, Acc={val_acc:.2f}%')
            print(f'  LR: {scheduler.get_last_lr()[0]:.6f}')
    
    training_time = time.time() - start_time
    
    # Final results
    print(f"\n=== Training Complete ===")
    print(f"Training time: {training_time:.1f} seconds")
    print(f"Best validation accuracy: {best_val_acc:.2f}%")
    print(f"Final validation accuracy: {val_accs[-1]:.2f}%")
    
    # Generate detailed classification report
    model.eval()
    all_predictions = []
    all_targets = []
    
    with torch.no_grad():
        for data, targets in val_loader:
            data, targets = data.to(device), targets.to(device)
            outputs = model(data)
            _, predicted = torch.max(outputs, 1)
            all_predictions.extend(predicted.cpu().numpy())
            all_targets.extend(targets.cpu().numpy())
    
    print(f"\n=== Classification Report ===")
    print(classification_report(all_targets, all_predictions))
    
    # Create results summary
    results_df = pd.DataFrame({
        'epoch': range(1, len(train_losses) + 1),
        'train_loss': train_losses,
        'val_loss': val_losses,
        'train_acc': train_accs,
        'val_acc': val_accs
    })
    results_df.to_csv('/tmp/training_results.csv', index=False)
    print("Results saved to /tmp/training_results.csv")
    
    # Plot results
    if CONFIG['plot_results']:
        plot_training_history(train_losses, val_losses, train_accs, val_accs)
    
    print("\n=== Environment Verification ===")
    print("✅ PyTorch:", torch.__version__)
    print("✅ NumPy:", np.__version__)
    print("✅ Matplotlib:", plt.matplotlib.__version__)
    print("✅ Pandas:", pd.__version__)
    print("✅ All packages working correctly!")
    
    print(f"\n=== Files Created ===")
    print("- Model: /tmp/best_model.pth")
    print("- Results: /tmp/training_results.csv") 
    print("- Plot: /tmp/training_curves.png")

if __name__ == "__main__":
    main()