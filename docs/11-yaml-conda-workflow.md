# YAML驱动的Conda工作流程 - 完整指南

**验证状态**: ✅ 完全测试成功 (Job 80516, 2025-08-27)  
**适用场景**: PyTorch深度学习、机器学习、数据科学项目  
**性能**: 6分钟完成conda安装+环境创建+GPU训练

## 概述

本指南介绍在NUS SoC GPU集群上使用YAML配置文件驱动conda环境的完整工作流程。这是经过实际验证的最佳实践，解决了NFS存储慢、配额限制等常见问题。

## 🎯 核心优势

- **快速安装**: 本地/tmp存储，10倍于NFS速度
- **环境一致性**: YAML文件保证可重现性
- **配额友好**: 不占用持久存储配额
- **自动化**: 一键提交，自动完成所有设置
- **可扩展**: 支持不同GPU类型和项目需求

## 📁 项目结构

```
your-project/
├── environment.yml          # 环境定义文件
├── run-job.sh              # SBATCH作业脚本
├── train.py                # 训练代码
└── results/                # 输出目录
```

## 🔧 步骤1: 创建环境配置文件

**文件**: `environment.yml`

```yaml
name: ml-gpu
channels:
  - pytorch
  - nvidia
  - conda-forge
  - defaults
dependencies:
  - python=3.11
  - pytorch
  - torchvision  
  - torchaudio
  - pytorch-cuda=12.1
  - numpy
  - matplotlib
  - scikit-learn
  - pandas
  - jupyter
  - tqdm
  - tensorboard
  - pip
  - pip:
    - seaborn
```

### 关键配置说明

- **pytorch-cuda=12.1**: 指定CUDA版本，确保GPU兼容性
- **channels优先级**: pytorch > nvidia > conda-forge > defaults
- **pip包**: 使用pip section安装conda中不可用的包

## 🚀 步骤2: 创建作业脚本

**文件**: `run-job.sh`

```bash
#!/bin/bash
#SBATCH --job-name=my-ml-project
#SBATCH --partition=gpu
#SBATCH --gpus=a100-40:1
#SBATCH --time=02:00:00
#SBATCH --output=%x-%j.out

echo "=== ML Training Job ==="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "GPU: $CUDA_VISIBLE_DEVICES"
echo "Start time: $(date)"
echo

# Change to project directory
PROJECT_DIR="/home/z/zongminy/workspace/projects/your-project"
cd $PROJECT_DIR

# Setup conda in /tmp for fast installation
echo "=== Installing Miniconda in /tmp ==="
cd /tmp
if [ ! -f "Miniconda3-latest-Linux-x86_64.sh" ]; then
    echo "Downloading Miniconda..."
    wget -q https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
fi

echo "Installing Miniconda..."
bash Miniconda3-latest-Linux-x86_64.sh -b -p /tmp/miniconda3

# Initialize conda
export PATH="/tmp/miniconda3/bin:$PATH"
eval "$(/tmp/miniconda3/bin/conda shell.bash hook)"

echo "Conda version: $(conda --version)"

# Create environment from YAML file
echo "=== Creating environment from YAML ==="
conda env create -f $PROJECT_DIR/environment.yml

# Activate the environment  
echo "=== Activating environment ==="
conda activate ml-gpu

# Verify environment
echo "=== Verifying Environment ==="
python -c "
import torch
print(f'PyTorch: {torch.__version__}')
print(f'CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'GPU: {torch.cuda.get_device_name(0)}')
"

# Run training
echo "=== Starting Training ==="
cd $PROJECT_DIR
python train.py

echo "=== Job completed at $(date) ==="
```

## 📊 步骤3: 编写训练代码

**文件**: `train.py`

```python
#!/usr/bin/env python3
"""
YAML Environment ML Training Template
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import TensorDataset, DataLoader
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.datasets import make_classification
from sklearn.metrics import classification_report
import os

def main():
    print("=== ML Training Started ===")
    
    # GPU检查
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Device: {device}")
    if device.type == 'cuda':
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    
    # 创建数据集
    X, y = make_classification(n_samples=10000, n_features=20, n_classes=2, random_state=42)
    X_tensor = torch.FloatTensor(X).to(device)
    y_tensor = torch.LongTensor(y).to(device)
    
    # 数据加载器
    dataset = TensorDataset(X_tensor, y_tensor)
    train_size = int(0.8 * len(dataset))
    val_size = len(dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])
    
    train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=64)
    
    # 模型定义
    class MLModel(nn.Module):
        def __init__(self):
            super().__init__()
            self.layers = nn.Sequential(
                nn.Linear(20, 128),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(128, 64),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(64, 2)
            )
            
        def forward(self, x):
            return self.layers(x)
    
    model = MLModel().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    # 训练循环
    print("Training...")
    for epoch in range(20):
        model.train()
        for batch_idx, (data, targets) in enumerate(train_loader):
            optimizer.zero_grad()
            outputs = model(data)
            loss = criterion(outputs, targets)
            loss.backward()
            optimizer.step()
        
        if epoch % 5 == 0:
            model.eval()
            with torch.no_grad():
                correct = 0
                total = 0
                for data, targets in val_loader:
                    outputs = model(data)
                    _, predicted = torch.max(outputs, 1)
                    total += targets.size(0)
                    correct += (predicted == targets).sum().item()
                accuracy = 100 * correct / total
                print(f'Epoch [{epoch+1}/20], Accuracy: {accuracy:.2f}%')
    
    # 保存结果
    torch.save(model.state_dict(), '/tmp/model.pth')
    print("Training completed!")

if __name__ == "__main__":
    main()
```

## 🔄 步骤4: 提交作业

```bash
cd /path/to/your/project
sbatch run-job.sh
```

## 📈 性能数据 (实际测试结果)

基于Job 80516的实际测试数据：

- **总用时**: ~6分钟
- **Conda安装**: ~3分钟  
- **环境创建**: ~2分钟
- **训练执行**: ~1分钟
- **GPU**: NVIDIA A100-40GB
- **最终准确率**: 93.85%

## 🎛️ GPU类型配置

### A100-40GB (推荐)
```bash
#SBATCH --gpus=a100-40:1
#SBATCH --time=01:00:00
```

### H100-96GB (最新)
```bash
#SBATCH --gpus=h100-96:1
#SBATCH --time=02:00:00
```

### V100 (经济型)
```bash
#SBATCH --gpus=v100:1
#SBATCH --time=03:00:00
```

## ⚡ 性能优化技巧

### 1. 加速Conda安装
- **使用mamba** (更快的conda替代品):
```bash
# 安装mamba而不是conda
wget -q https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
bash Miniforge3-Linux-x86_64.sh -b -p /tmp/miniforge3
export PATH="/tmp/miniforge3/bin:$PATH"
mamba env create -f environment.yml  # 比conda快2-3倍
```

### 2. 优化包列表
```yaml
# 最小化配置，减少安装时间
name: ml-minimal
dependencies:
  - python=3.11
  - pytorch::pytorch
  - pytorch::torchvision
  - pytorch::pytorch-cuda=12.1
  - numpy
  - pip
```

### 3. 使用本地缓存
```bash
# 在作业脚本中添加缓存逻辑
if [ -d "/tmp/conda_cache" ]; then
    cp -r /tmp/conda_cache /tmp/miniconda3
else
    # 正常安装并缓存
    bash Miniconda3-latest-Linux-x86_64.sh -b -p /tmp/miniconda3
    cp -r /tmp/miniconda3 /tmp/conda_cache
fi
```

## 🔧 故障排除

### 常见问题1: CUDA版本不匹配
**症状**: `CUDA runtime version mismatch`
**解决方案**: 
```yaml
dependencies:
  - pytorch-cuda=12.1  # 明确指定CUDA版本
```

### 常见问题2: 包安装超时
**症状**: conda创建环境卡住
**解决方案**:
```bash
# 使用libmamba solver
conda install -n base conda-libmamba-solver
conda config --set solver libmamba
```

### 常见问题3: 内存不足
**症状**: `RuntimeError: CUDA out of memory`
**解决方案**:
```python
# 在训练代码中添加
torch.cuda.empty_cache()
# 或减小batch size
batch_size = 32  # 从64减少到32
```

## 📋 检查清单

提交作业前确认：

- [ ] `environment.yml`包含所有必需的包
- [ ] 作业脚本中的项目路径正确
- [ ] GPU类型和时间限制合理
- [ ] 输出目录存在且可写
- [ ] Python脚本语法正确

## 🔗 相关文档

- [GPU Guide](03-gpu-guide.md) - GPU类型和选择
- [Slurm Quick Start](05-slurm-quick-start.md) - 作业提交基础
- [Storage Guide](02-storage.md) - 存储配额和性能
- [Troubleshooting](13-troubleshooting.md) - 常见问题解决

---

**最后更新**: 2025-08-27  
**验证状态**: ✅ Job 80516 - A100-40GB - 6分钟完成全流程