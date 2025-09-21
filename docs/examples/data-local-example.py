#!/usr/bin/env python3
"""
本地数据集处理示例
适用于自己生成或已有的本地数据集
"""

import torch
from torch.utils.data import Dataset, DataLoader, TensorDataset
import numpy as np
import pandas as pd
import os
import time
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
import h5py
import json

class CustomImageDataset(Dataset):
    """自定义图像数据集类"""
    
    def __init__(self, data_dir, transform=None):
        self.data_dir = data_dir
        self.transform = transform
        
        # 加载图像路径和标签
        self.image_paths = []
        self.labels = []
        
        # 假设数据目录结构为: data_dir/class_name/image_files
        for class_idx, class_name in enumerate(sorted(os.listdir(data_dir))):
            class_dir = os.path.join(data_dir, class_name)
            if os.path.isdir(class_dir):
                for image_file in os.listdir(class_dir):
                    if image_file.endswith(('.png', '.jpg', '.jpeg')):
                        self.image_paths.append(os.path.join(class_dir, image_file))
                        self.labels.append(class_idx)
    
    def __len__(self):
        return len(self.image_paths)
    
    def __getitem__(self, idx):
        # 这里简化处理，实际应该加载真实图像
        # image = PIL.Image.open(self.image_paths[idx])
        # if self.transform:
        #     image = self.transform(image)
        
        # 为演示目的，生成随机数据
        image = torch.randn(3, 224, 224)  # RGB, 224x224
        label = self.labels[idx] if idx < len(self.labels) else 0
        
        return image, label

class NumpyDataset(Dataset):
    """从NumPy数组创建的数据集"""
    
    def __init__(self, data_path, label_path, transform=None):
        self.data = np.load(data_path)
        self.labels = np.load(label_path)
        self.transform = transform
        
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        sample = torch.FloatTensor(self.data[idx])
        label = torch.LongTensor([self.labels[idx]])[0]
        
        if self.transform:
            sample = self.transform(sample)
            
        return sample, label

def create_synthetic_datasets():
    """创建合成数据集用于演示"""
    print("=== 创建合成数据集 ===")
    
    # 设置数据目录
    data_dirs = {
        'home': '/home/z/zongminy/workspace/projects/dataset-test/data',
        'scratch': '/mnt/scratch/z/zongminy/datasets',
        'tmp': '/tmp/synthetic_data'
    }
    
    for name, data_dir in data_dirs.items():
        os.makedirs(data_dir, exist_ok=True)
        print(f"创建 {name} 数据集到 {data_dir}")
        
        # 1. 图像分类数据集 (模拟)
        image_data = np.random.randint(0, 255, (1000, 224, 224, 3), dtype=np.uint8)
        image_labels = np.random.randint(0, 10, 1000)
        
        np.save(f'{data_dir}/images.npy', image_data)
        np.save(f'{data_dir}/image_labels.npy', image_labels)
        
        # 2. 时间序列数据
        time_series = np.random.randn(5000, 50, 10)  # 5000个序列，每个50步，10个特征
        ts_labels = np.random.randint(0, 3, 5000)
        
        np.save(f'{data_dir}/timeseries.npy', time_series)
        np.save(f'{data_dir}/ts_labels.npy', ts_labels)
        
        # 3. 表格数据
        tabular_data = np.random.randn(10000, 20)
        tabular_labels = (tabular_data[:, 0] + tabular_data[:, 1] > 0).astype(int)
        
        df = pd.DataFrame(tabular_data, columns=[f'feature_{i}' for i in range(20)])
        df['label'] = tabular_labels
        df.to_csv(f'{data_dir}/tabular.csv', index=False)
        
        # 4. 大型数组数据 (HDF5格式)
        with h5py.File(f'{data_dir}/large_dataset.h5', 'w') as f:
            # 创建大型数据集
            large_data = f.create_dataset('data', (50000, 100), dtype='f')
            large_labels = f.create_dataset('labels', (50000,), dtype='i')
            
            # 分块写入数据
            chunk_size = 5000
            for i in range(0, 50000, chunk_size):
                end_idx = min(i + chunk_size, 50000)
                large_data[i:end_idx] = np.random.randn(end_idx - i, 100)
                large_labels[i:end_idx] = np.random.randint(0, 5, end_idx - i)
        
        print(f"✅ {name} 数据集创建完成")
    
    return data_dirs

def test_data_loading_performance(data_dirs):
    """测试不同存储位置的数据加载性能"""
    print("\n=== 数据加载性能测试 ===")
    
    test_data = np.random.randn(1000, 100).astype(np.float32)
    
    results = {}
    
    for name, data_dir in data_dirs.items():
        print(f"\n{name.upper()} 存储性能测试:")
        
        file_path = f'{data_dir}/perf_test.npy'
        
        # 写入测试
        start_time = time.time()
        np.save(file_path, test_data)
        write_time = time.time() - start_time
        
        # 读取测试
        start_time = time.time()
        loaded_data = np.load(file_path)
        read_time = time.time() - start_time
        
        # 批量读取测试
        dataset = NumpyDataset(
            f'{data_dir}/images.npy',
            f'{data_dir}/image_labels.npy'
        )
        dataloader = DataLoader(dataset, batch_size=32, num_workers=2)
        
        start_time = time.time()
        for batch_idx, (data, labels) in enumerate(dataloader):
            if batch_idx >= 10:  # 只测试10个批次
                break
        batch_time = time.time() - start_time
        
        results[name] = {
            'write_time': write_time,
            'read_time': read_time,
            'batch_time': batch_time
        }
        
        print(f"  写入时间: {write_time:.3f}s")
        print(f"  读取时间: {read_time:.3f}s")
        print(f"  批处理时间: {batch_time:.3f}s (10 batches)")
        
        # 清理测试文件
        if os.path.exists(file_path):
            os.remove(file_path)
    
    return results

def demonstrate_custom_datasets(data_dirs):
    """演示自定义数据集的使用"""
    print("\n=== 自定义数据集使用演示 ===")
    
    # 使用scratch目录的数据
    scratch_dir = data_dirs['scratch']
    
    # 1. NumPy数据集
    print("1. NumPy数据集:")
    numpy_dataset = NumpyDataset(
        f'{scratch_dir}/images.npy',
        f'{scratch_dir}/image_labels.npy'
    )
    numpy_loader = DataLoader(numpy_dataset, batch_size=16, shuffle=True)
    
    batch_data, batch_labels = next(iter(numpy_loader))
    print(f"   批次数据: {batch_data.shape}, 标签: {batch_labels.shape}")
    
    # 2. CSV数据集
    print("2. CSV数据集:")
    df = pd.read_csv(f'{scratch_dir}/tabular.csv')
    
    # 转换为PyTorch张量
    features = torch.FloatTensor(df.drop('label', axis=1).values)
    labels = torch.LongTensor(df['label'].values)
    
    csv_dataset = TensorDataset(features, labels)
    csv_loader = DataLoader(csv_dataset, batch_size=32, shuffle=True)
    
    batch_features, batch_csv_labels = next(iter(csv_loader))
    print(f"   表格数据: {batch_features.shape}, 标签: {batch_csv_labels.shape}")
    
    # 3. HDF5数据集
    print("3. HDF5大型数据集:")
    with h5py.File(f'{scratch_dir}/large_dataset.h5', 'r') as f:
        # 只读取一部分数据
        sample_data = f['data'][:100]  # 读取前100个样本
        sample_labels = f['labels'][:100]
        
        print(f"   HDF5数据: {sample_data.shape}, 标签: {sample_labels.shape}")
        
        # 转换为PyTorch数据集
        hdf5_dataset = TensorDataset(
            torch.FloatTensor(sample_data),
            torch.LongTensor(sample_labels)
        )
        hdf5_loader = DataLoader(hdf5_dataset, batch_size=20)
        
        batch_h5, labels_h5 = next(iter(hdf5_loader))
        print(f"   HDF5批次: {batch_h5.shape}, 标签: {labels_h5.shape}")

def demonstrate_data_preprocessing():
    """演示数据预处理流程"""
    print("\n=== 数据预处理演示 ===")
    
    # 1. 数据标准化
    print("1. 数据标准化:")
    raw_data = np.random.randn(1000, 10) * 5 + 2  # 有偏移和缩放的数据
    
    # 计算统计信息
    mean = np.mean(raw_data, axis=0)
    std = np.std(raw_data, axis=0)
    
    # 标准化
    normalized_data = (raw_data - mean) / std
    print(f"   原始数据范围: [{raw_data.min():.2f}, {raw_data.max():.2f}]")
    print(f"   标准化后: [{normalized_data.min():.2f}, {normalized_data.max():.2f}]")
    
    # 2. 数据分割
    print("2. 训练/验证/测试分割:")
    X, y = np.random.randn(1000, 20), np.random.randint(0, 3, 1000)
    
    # 分割数据
    X_temp, X_test, y_temp, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=0.25, random_state=42)
    
    print(f"   训练集: {X_train.shape[0]} 样本")
    print(f"   验证集: {X_val.shape[0]} 样本") 
    print(f"   测试集: {X_test.shape[0]} 样本")
    
    # 3. 数据增强 (简化版)
    print("3. 数据增强:")
    def augment_data(data, noise_level=0.1):
        """添加高斯噪声进行数据增强"""
        noise = np.random.randn(*data.shape) * noise_level
        return data + noise
    
    original_size = len(X_train)
    augmented_X = augment_data(X_train)
    
    # 合并原始数据和增强数据
    X_train_aug = np.vstack([X_train, augmented_X])
    y_train_aug = np.hstack([y_train, y_train])
    
    print(f"   原始训练集: {original_size} 样本")
    print(f"   增强后: {len(X_train_aug)} 样本")

def save_and_load_configurations(data_dirs):
    """保存和加载数据配置"""
    print("\n=== 数据配置管理 ===")
    
    # 创建数据配置
    config = {
        'datasets': {
            'images': {
                'path': 'images.npy',
                'labels_path': 'image_labels.npy',
                'type': 'image_classification',
                'classes': 10,
                'shape': [224, 224, 3]
            },
            'timeseries': {
                'path': 'timeseries.npy',
                'labels_path': 'ts_labels.npy',
                'type': 'time_series',
                'sequence_length': 50,
                'features': 10
            },
            'tabular': {
                'path': 'tabular.csv',
                'type': 'tabular',
                'features': 20
            }
        },
        'preprocessing': {
            'normalize': True,
            'train_test_split': 0.8,
            'random_state': 42
        },
        'training': {
            'batch_size': 32,
            'num_workers': 2,
            'pin_memory': True
        }
    }
    
    # 保存配置到不同位置
    for name, data_dir in data_dirs.items():
        config_path = f'{data_dir}/dataset_config.json'
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"✅ 配置保存到 {name}: {config_path}")
    
    # 加载和使用配置
    config_path = f"{data_dirs['scratch']}/dataset_config.json"
    with open(config_path, 'r') as f:
        loaded_config = json.load(f)
    
    print("✅ 配置加载成功:")
    print(f"   数据集数量: {len(loaded_config['datasets'])}")
    print(f"   批次大小: {loaded_config['training']['batch_size']}")

def main():
    """主函数"""
    print("=== 本地数据集处理示例 ===")
    print(f"当前工作目录: {os.getcwd()}")
    
    # 创建合成数据集
    data_dirs = create_synthetic_datasets()
    
    # 性能测试
    performance_results = test_data_loading_performance(data_dirs)
    
    # 演示自定义数据集
    demonstrate_custom_datasets(data_dirs)
    
    # 数据预处理
    demonstrate_data_preprocessing()
    
    # 配置管理
    save_and_load_configurations(data_dirs)
    
    print("\n=== 性能总结 ===")
    for name, results in performance_results.items():
        print(f"{name.upper()}:")
        print(f"  写入: {results['write_time']:.3f}s")
        print(f"  读取: {results['read_time']:.3f}s") 
        print(f"  批处理: {results['batch_time']:.3f}s")
    
    print("\n=== 建议 ===")
    print("✅ /tmp: 最快的I/O，适合临时处理")
    print("✅ Scratch: 持久存储，适合大型数据集")
    print("✅ Home: 小型数据和配置文件")
    print("✅ HDF5: 适合超大数据集的分块处理")
    print("✅ JSON配置: 便于数据集管理和复现")

if __name__ == "__main__":
    main()