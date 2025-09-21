#!/usr/bin/env python3
"""
在线数据集下载和处理示例
适用于需要从网络下载数据集的情况
"""

import torch
import torchvision
import torchvision.transforms as transforms
from torch.utils.data import DataLoader
import os
import time
import requests
import pandas as pd
from sklearn.datasets import fetch_california_housing, load_digits
import numpy as np

def setup_data_directories():
    """设置数据目录"""
    # 使用/tmp作为缓存目录，速度最快
    cache_dir = '/tmp/datasets'
    
    # Scratch作为持久存储
    persistent_dir = '/mnt/scratch/z/zongminy/datasets'
    
    os.makedirs(cache_dir, exist_ok=True)
    os.makedirs(persistent_dir, exist_ok=True)
    
    return cache_dir, persistent_dir

def download_pytorch_datasets(cache_dir):
    """下载PyTorch官方数据集"""
    print("=== 下载PyTorch数据集 ===")
    
    # 1. MNIST - 经典手写数字
    print("下载MNIST数据集...")
    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.1307,), (0.3081,))
    ])
    
    train_dataset = torchvision.datasets.MNIST(
        root=f'{cache_dir}/mnist',
        train=True,
        download=True,
        transform=transform
    )
    
    test_dataset = torchvision.datasets.MNIST(
        root=f'{cache_dir}/mnist',
        train=False,
        download=True,
        transform=transform
    )
    
    print(f"✅ MNIST: {len(train_dataset)} 训练, {len(test_dataset)} 测试")
    
    # 2. CIFAR-10 - 彩色图像分类
    print("下载CIFAR-10数据集...")
    transform_cifar = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))
    ])
    
    cifar_train = torchvision.datasets.CIFAR10(
        root=f'{cache_dir}/cifar10',
        train=True,
        download=True,
        transform=transform_cifar
    )
    
    print(f"✅ CIFAR-10: {len(cifar_train)} 样本")
    
    return train_dataset, test_dataset, cifar_train

def download_sklearn_datasets(cache_dir):
    """下载Sklearn数据集"""
    print("\n=== 下载Sklearn数据集 ===")
    
    # 1. 加州房价数据集
    print("下载加州房价数据集...")
    housing = fetch_california_housing(data_home=cache_dir)
    print(f"✅ 加州房价: {housing.data.shape[0]} 样本, {housing.data.shape[1]} 特征")
    
    # 2. 手写数字数据集
    print("加载数字识别数据集...")
    digits = load_digits()
    print(f"✅ 手写数字: {digits.data.shape[0]} 样本, {digits.data.shape[1]} 特征")
    
    return housing, digits

def download_custom_datasets(cache_dir):
    """下载自定义数据集"""
    print("\n=== 下载自定义数据集 ===")
    
    datasets = [
        {
            'name': 'Iris',
            'url': 'https://archive.ics.uci.edu/ml/machine-learning-databases/iris/iris.data',
            'filename': 'iris.csv'
        },
        {
            'name': 'Wine',
            'url': 'https://archive.ics.uci.edu/ml/machine-learning-databases/wine/wine.data',
            'filename': 'wine.csv'
        }
    ]
    
    downloaded_files = []
    
    for dataset in datasets:
        try:
            print(f"下载 {dataset['name']} 数据集...")
            response = requests.get(dataset['url'], timeout=60)
            
            if response.status_code == 200:
                filepath = f"{cache_dir}/{dataset['filename']}"
                with open(filepath, 'w') as f:
                    f.write(response.text)
                
                # 验证下载的数据
                df = pd.read_csv(filepath, header=None)
                print(f"✅ {dataset['name']}: {df.shape[0]} 行, {df.shape[1]} 列")
                downloaded_files.append(filepath)
            else:
                print(f"❌ {dataset['name']}: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"❌ {dataset['name']}: {e}")
    
    return downloaded_files

def create_dataloaders(datasets, batch_size=64):
    """创建数据加载器"""
    print("\n=== 创建数据加载器 ===")
    
    train_dataset, test_dataset, cifar_dataset = datasets
    
    # MNIST数据加载器
    train_loader = DataLoader(
        train_dataset, 
        batch_size=batch_size, 
        shuffle=True,
        num_workers=2,
        pin_memory=True
    )
    
    test_loader = DataLoader(
        test_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=2,
        pin_memory=True
    )
    
    # CIFAR-10数据加载器
    cifar_loader = DataLoader(
        cifar_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=2,
        pin_memory=True
    )
    
    print(f"✅ 数据加载器创建完成 (batch_size={batch_size})")
    
    # 测试数据加载
    print("测试数据加载...")
    
    # MNIST批次
    batch_data, batch_labels = next(iter(train_loader))
    print(f"MNIST批次: {batch_data.shape}, 标签: {batch_labels.shape}")
    
    # CIFAR批次
    cifar_batch, cifar_labels = next(iter(cifar_loader))
    print(f"CIFAR批次: {cifar_batch.shape}, 标签: {cifar_labels.shape}")
    
    return train_loader, test_loader, cifar_loader

def save_datasets_to_scratch(datasets, sklearn_data, persistent_dir):
    """保存数据集到持久存储"""
    print("\n=== 保存到持久存储 ===")
    
    # 保存PyTorch数据集样本
    train_dataset, test_dataset, cifar_dataset = datasets
    
    # 获取一些样本保存
    sample_data, sample_labels = [], []
    for i in range(min(1000, len(train_dataset))):
        data, label = train_dataset[i]
        sample_data.append(data.numpy())
        sample_labels.append(label)
    
    sample_data = np.array(sample_data)
    sample_labels = np.array(sample_labels)
    
    np.save(f'{persistent_dir}/mnist_sample_data.npy', sample_data)
    np.save(f'{persistent_dir}/mnist_sample_labels.npy', sample_labels)
    print(f"✅ MNIST样本保存: {sample_data.shape}")
    
    # 保存sklearn数据集
    housing, digits = sklearn_data
    
    np.save(f'{persistent_dir}/housing_data.npy', housing.data)
    np.save(f'{persistent_dir}/housing_target.npy', housing.target)
    print(f"✅ 房价数据保存: {housing.data.shape}")
    
    np.save(f'{persistent_dir}/digits_data.npy', digits.data)
    np.save(f'{persistent_dir}/digits_target.npy', digits.target)
    print(f"✅ 数字数据保存: {digits.data.shape}")

def demonstrate_online_training():
    """演示在线数据训练流程"""
    print("\n=== 在线训练演示 ===")
    
    # 设置设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"使用设备: {device}")
    
    # 使用之前创建的数据集进行简单训练演示
    from sklearn.datasets import make_classification
    from torch.utils.data import TensorDataset
    
    # 生成分类数据
    X, y = make_classification(n_samples=5000, n_features=20, n_classes=2, random_state=42)
    
    # 转换为PyTorch张量
    X_tensor = torch.FloatTensor(X).to(device)
    y_tensor = torch.LongTensor(y).to(device)
    
    # 创建数据集和数据加载器
    dataset = TensorDataset(X_tensor, y_tensor)
    dataloader = DataLoader(dataset, batch_size=64, shuffle=True)
    
    # 简单模型
    model = torch.nn.Sequential(
        torch.nn.Linear(20, 64),
        torch.nn.ReLU(),
        torch.nn.Linear(64, 2)
    ).to(device)
    
    # 训练几个步骤演示
    optimizer = torch.optim.Adam(model.parameters())
    criterion = torch.nn.CrossEntropyLoss()
    
    print("开始训练演示...")
    model.train()
    total_loss = 0
    
    for batch_idx, (data, targets) in enumerate(dataloader):
        if batch_idx >= 10:  # 只训练10个批次作为演示
            break
            
        optimizer.zero_grad()
        outputs = model(data)
        loss = criterion(outputs, targets)
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
    
    avg_loss = total_loss / 10
    print(f"✅ 训练演示完成，平均损失: {avg_loss:.4f}")

def main():
    """主函数"""
    print("=== 在线数据集处理示例 ===")
    
    # 设置目录
    cache_dir, persistent_dir = setup_data_directories()
    print(f"缓存目录: {cache_dir}")
    print(f"持久目录: {persistent_dir}")
    
    # 下载不同类型的数据集
    start_time = time.time()
    
    pytorch_datasets = download_pytorch_datasets(cache_dir)
    sklearn_data = download_sklearn_datasets(cache_dir)
    custom_files = download_custom_datasets(cache_dir)
    
    download_time = time.time() - start_time
    print(f"\n总下载时间: {download_time:.1f} 秒")
    
    # 创建数据加载器
    dataloaders = create_dataloaders(pytorch_datasets)
    
    # 保存到持久存储
    save_datasets_to_scratch(pytorch_datasets, sklearn_data, persistent_dir)
    
    # 演示训练流程
    demonstrate_online_training()
    
    print("\n=== 总结 ===")
    print("✅ PyTorch数据集: MNIST, CIFAR-10")
    print("✅ Sklearn数据集: 房价, 手写数字")
    print("✅ 自定义数据集: HTTP下载")
    print("✅ 数据加载器: 批处理, GPU优化")
    print("✅ 持久存储: 保存到scratch")
    print("✅ 训练演示: GPU加速训练")
    print(f"✅ 缓存目录大小: {sum(os.path.getsize(os.path.join(cache_dir, f)) for f in os.listdir(cache_dir) if os.path.isfile(os.path.join(cache_dir, f))) / (1024**2):.1f} MB")

if __name__ == "__main__":
    main()