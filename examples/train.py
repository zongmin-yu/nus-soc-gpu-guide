#!/usr/bin/env python3
"""
YAML Environment Test Training Script
使用从environment.yml创建的环境进行机器学习训练
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import TensorDataset, DataLoader
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import sklearn.metrics
from sklearn.datasets import make_classification
from tqdm import tqdm
import os
import time

def main():
    print("=== YAML Environment Training Test ===")
    print(f"PyTorch版本: {torch.__version__}")
    
    # 检查GPU
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"使用设备: {device}")
    
    if device.type == 'cuda':
        print(f"GPU名称: {torch.cuda.get_device_name(0)}")
        print(f"GPU内存: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f}GB")
    
    # 使用sklearn创建分类数据集
    print("\n=== 创建分类数据集 ===")
    X, y = make_classification(
        n_samples=10000, 
        n_features=20, 
        n_classes=2, 
        n_redundant=0, 
        random_state=42
    )
    
    # 转换为PyTorch张量
    X_tensor = torch.FloatTensor(X).to(device)
    y_tensor = torch.LongTensor(y).to(device)
    
    print(f"数据集大小: {X_tensor.shape}")
    print(f"类别分布: {torch.bincount(y_tensor)}")
    
    # 创建数据加载器
    dataset = TensorDataset(X_tensor, y_tensor)
    train_size = int(0.8 * len(dataset))
    val_size = len(dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])
    
    train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=64, shuffle=False)
    
    # 定义神经网络模型
    class MLClassifier(nn.Module):
        def __init__(self, input_size, hidden_size=128, num_classes=2):
            super(MLClassifier, self).__init__()
            self.fc1 = nn.Linear(input_size, hidden_size)
            self.relu1 = nn.ReLU()
            self.dropout1 = nn.Dropout(0.3)
            self.fc2 = nn.Linear(hidden_size, hidden_size // 2)
            self.relu2 = nn.ReLU()
            self.dropout2 = nn.Dropout(0.3)
            self.fc3 = nn.Linear(hidden_size // 2, num_classes)
            
        def forward(self, x):
            x = self.dropout1(self.relu1(self.fc1(x)))
            x = self.dropout2(self.relu2(self.fc2(x)))
            x = self.fc3(x)
            return x
    
    # 初始化模型
    model = MLClassifier(input_size=20).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    print(f"\n=== 模型结构 ===")
    print(model)
    print(f"参数数量: {sum(p.numel() for p in model.parameters())}")
    
    # 训练循环
    print("\n=== 开始训练 ===")
    num_epochs = 20
    train_losses = []
    val_accuracies = []
    
    for epoch in range(num_epochs):
        # 训练阶段
        model.train()
        train_loss = 0.0
        
        for batch_idx, (data, targets) in enumerate(train_loader):
            optimizer.zero_grad()
            outputs = model(data)
            loss = criterion(outputs, targets)
            loss.backward()
            optimizer.step()
            train_loss += loss.item()
        
        # 验证阶段
        model.eval()
        correct = 0
        total = 0
        
        with torch.no_grad():
            for data, targets in val_loader:
                outputs = model(data)
                _, predicted = torch.max(outputs.data, 1)
                total += targets.size(0)
                correct += (predicted == targets).sum().item()
        
        accuracy = 100 * correct / total
        avg_train_loss = train_loss / len(train_loader)
        
        train_losses.append(avg_train_loss)
        val_accuracies.append(accuracy)
        
        if epoch % 5 == 0:
            print(f'Epoch [{epoch+1}/{num_epochs}], Loss: {avg_train_loss:.4f}, Val Acc: {accuracy:.2f}%')
    
    # 最终评估
    print(f"\n=== 最终结果 ===")
    print(f"最终训练损失: {train_losses[-1]:.4f}")
    print(f"最终验证准确率: {val_accuracies[-1]:.2f}%")
    
    # 测试所有环境中的包是否正常工作
    print("\n=== 环境包测试 ===")
    
    # 测试pandas
    df = pd.DataFrame({
        'epoch': range(1, num_epochs + 1),
        'train_loss': train_losses,
        'val_accuracy': val_accuracies
    })
    print("✓ Pandas工作正常")
    print(df.head())
    
    # 测试matplotlib（保存图片而不显示）
    plt.figure(figsize=(12, 4))
    plt.subplot(1, 2, 1)
    plt.plot(train_losses)
    plt.title('Training Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    
    plt.subplot(1, 2, 2)
    plt.plot(val_accuracies)
    plt.title('Validation Accuracy')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy (%)')
    
    plt.tight_layout()
    plt.savefig('/tmp/training_results.png', dpi=150, bbox_inches='tight')
    print("✓ Matplotlib工作正常 - 图片已保存到 /tmp/training_results.png")
    
    # 测试scikit-learn
    from sklearn.metrics import classification_report
    model.eval()
    all_predictions = []
    all_targets = []
    
    with torch.no_grad():
        for data, targets in val_loader:
            outputs = model(data)
            _, predicted = torch.max(outputs, 1)
            all_predictions.extend(predicted.cpu().numpy())
            all_targets.extend(targets.cpu().numpy())
    
    print("✓ Scikit-learn工作正常")
    print(classification_report(all_targets, all_predictions))
    
    # 保存模型
    torch.save({
        'model_state_dict': model.state_dict(),
        'model_architecture': 'MLClassifier',
        'input_size': 20,
        'final_accuracy': val_accuracies[-1],
        'training_history': {
            'losses': train_losses,
            'accuracies': val_accuracies
        }
    }, '/tmp/yaml_env_model.pth')
    
    print(f"\n=== 训练完成 ===")
    print(f"模型已保存到: /tmp/yaml_env_model.pth")
    print(f"训练图表已保存到: /tmp/training_results.png")
    print("所有YAML环境中的包都工作正常！")

if __name__ == "__main__":
    main()