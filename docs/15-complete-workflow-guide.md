# 🚀 完整工作流程指南 - 从零开始到运行GPU作业

**创建时间**: 2025-09-21
**验证状态**: ✅ 完全测试通过

## 📋 概述

本指南将带你从零开始，一步步完成:
1. 创建conda环境配置
2. 编写训练脚本
3. 提交GPU作业
4. 监控和管理作业

---

## 🎯 步骤1: 创建项目目录

```bash
# 在home目录创建项目
cd ~
mkdir -p workspace/my-first-ml-project
cd workspace/my-first-ml-project
```

---

## 🎯 步骤2: 创建Conda环境配置文件

创建 `environment.yml`:

```bash
cat > environment.yml << 'EOF'
name: ml-gpu
channels:
  - pytorch
  - nvidia
  - conda-forge
  - defaults
dependencies:
  - python=3.11
  - pytorch
  - pytorch-cuda=12.1
  - torchvision
  - numpy
  - matplotlib
  - scikit-learn
  - pandas
  - tqdm
  - pip
  - pip:
    - tensorboard
EOF
```

---

## 🎯 步骤3: 编写训练脚本

创建 `train.py`:

```bash
cat > train.py << 'EOF'
#!/usr/bin/env python3
"""
简单的MNIST训练脚本示例
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
import time

# 定义简单的CNN模型
class SimpleCNN(nn.Module):
    def __init__(self):
        super(SimpleCNN, self).__init__()
        self.conv1 = nn.Conv2d(1, 32, 3, 1)
        self.conv2 = nn.Conv2d(32, 64, 3, 1)
        self.fc1 = nn.Linear(9216, 128)
        self.fc2 = nn.Linear(128, 10)

    def forward(self, x):
        x = torch.relu(self.conv1(x))
        x = torch.relu(self.conv2(x))
        x = torch.max_pool2d(x, 2)
        x = torch.flatten(x, 1)
        x = torch.relu(self.fc1(x))
        x = self.fc2(x)
        return torch.log_softmax(x, dim=1)

def main():
    # 检查GPU
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"使用设备: {device}")

    if torch.cuda.is_available():
        print(f"GPU型号: {torch.cuda.get_device_name(0)}")
        print(f"GPU内存: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")

    # 数据准备
    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.1307,), (0.3081,))
    ])

    print("下载MNIST数据集...")
    train_dataset = datasets.MNIST('/tmp/data', train=True, download=True, transform=transform)
    test_dataset = datasets.MNIST('/tmp/data', train=False, transform=transform)

    train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True, num_workers=2)
    test_loader = DataLoader(test_dataset, batch_size=1000, shuffle=False, num_workers=2)

    # 模型、损失函数、优化器
    model = SimpleCNN().to(device)
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.NLLLoss()

    # 训练
    print("开始训练...")
    model.train()
    start_time = time.time()

    for epoch in range(5):  # 训练5个epoch
        epoch_loss = 0
        for batch_idx, (data, target) in enumerate(train_loader):
            data, target = data.to(device), target.to(device)

            optimizer.zero_grad()
            output = model(data)
            loss = criterion(output, target)
            loss.backward()
            optimizer.step()

            epoch_loss += loss.item()

            if batch_idx % 100 == 0:
                print(f'Epoch {epoch}, Batch {batch_idx}/{len(train_loader)}, Loss: {loss.item():.4f}')

        avg_loss = epoch_loss / len(train_loader)
        print(f'Epoch {epoch} 完成, 平均损失: {avg_loss:.4f}')

    train_time = time.time() - start_time
    print(f"训练完成! 用时: {train_time:.2f}秒")

    # 测试
    print("评估模型...")
    model.eval()
    correct = 0
    total = 0

    with torch.no_grad():
        for data, target in test_loader:
            data, target = data.to(device), target.to(device)
            output = model(data)
            pred = output.argmax(dim=1)
            correct += pred.eq(target).sum().item()
            total += target.size(0)

    accuracy = 100. * correct / total
    print(f"测试准确率: {accuracy:.2f}%")

    # 保存模型
    model_path = '/tmp/mnist_model.pth'
    torch.save(model.state_dict(), model_path)
    print(f"模型已保存到: {model_path}")

if __name__ == "__main__":
    main()
EOF

chmod +x train.py
```

---

## 🎯 步骤4: 创建作业提交脚本

创建 `run_job.sh`:

```bash
cat > run_job.sh << 'EOF'
#!/bin/bash
#SBATCH --job-name=my-first-ml
#SBATCH --partition=gpu
#SBATCH --gpus=1
#SBATCH --time=30:00
#SBATCH --output=output-%j.log
#SBATCH --error=error-%j.log

# 显示作业信息
echo "=========================================="
echo "作业开始时间: $(date)"
echo "作业ID: $SLURM_JOB_ID"
echo "节点名称: $(hostname)"
echo "工作目录: $(pwd)"
echo "=========================================="

# 检查GPU分配
echo "GPU信息:"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
echo "=========================================="

# 设置项目目录
PROJECT_DIR=$HOME/workspace/my-first-ml-project
cd $PROJECT_DIR

# 安装Conda到临时目录（快速安装）
echo "安装Conda环境..."
cd /tmp

# 检查是否已有Miniconda
if [ ! -f Miniconda3-latest-Linux-x86_64.sh ]; then
    wget -q https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
fi

# 安装到/tmp (本地NVMe，速度快)
bash Miniconda3-latest-Linux-x86_64.sh -b -p /tmp/miniconda3
export PATH=/tmp/miniconda3/bin:$PATH
source /tmp/miniconda3/etc/profile.d/conda.sh

# 创建环境
echo "创建Conda环境..."
conda env create -f $PROJECT_DIR/environment.yml -q

# 激活环境
conda activate ml-gpu

# 显示环境信息
echo "Python版本: $(python --version)"
echo "PyTorch版本:"
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import torch; print(f'CUDA可用: {torch.cuda.is_available()}')"

echo "=========================================="

# 运行训练脚本
echo "开始训练..."
cd $PROJECT_DIR
python train.py

# 完成
echo "=========================================="
echo "作业完成时间: $(date)"
echo "=========================================="
EOF

chmod +x run_job.sh
```

---

## 🎯 步骤5: 提交作业

```bash
# 提交作业到GPU队列
sbatch run_job.sh
```

输出示例:
```
Submitted batch job 12345
```

---

## 🎯 步骤6: 监控作业

### 查看队列状态
```bash
# 查看自己的作业
squeue -u $USER

# 输出示例:
#   JOBID PARTITION     NAME     USER ST       TIME  NODES NODELIST(REASON)
#   12345       gpu my-first zongminy  R       0:30      1 xgpg1
```

### 实时查看输出
```bash
# 监控输出文件
tail -f output-12345.log
```

### 查看错误信息
```bash
# 如果有错误
tail -f error-12345.log
```

---

## 🎯 步骤7: 作业管理

### 取消作业
```bash
# 如果需要取消
scancel 12345
```

### 查看作业历史
```bash
# 查看已完成的作业
sacct -u $USER --format=JobID,JobName,Partition,State,ExitCode,Elapsed
```

---

## 📊 预期输出示例

成功运行后，`output-12345.log` 应该包含：

```
==========================================
作业开始时间: Sat Sep 21 10:00:00 +08 2025
作业ID: 12345
节点名称: xgpg1
工作目录: /home/z/zongminy/workspace/my-first-ml-project
==========================================
GPU信息:
NVIDIA A100-PCIE-40GB, 40960 MiB
==========================================
安装Conda环境...
创建Conda环境...
Python版本: Python 3.11.0
PyTorch版本:
PyTorch: 2.5.1
CUDA可用: True
==========================================
开始训练...
使用设备: cuda
GPU型号: NVIDIA A100-PCIE-40GB
GPU内存: 40.0 GB
下载MNIST数据集...
开始训练...
Epoch 0, Batch 0/938, Loss: 2.3021
...
测试准确率: 98.75%
模型已保存到: /tmp/mnist_model.pth
==========================================
作业完成时间: Sat Sep 21 10:05:00 +08 2025
==========================================
```

---

## 🎯 常见问题解决

### Q1: 作业一直在排队 (PD状态)
```bash
# 检查原因
squeue -u $USER -o "%.10i %.9P %.8j %.8u %.2t %.10M %.6D %R"

# 可能原因:
# - (Priority) - 等待更高优先级作业
# - (Resources) - 等待GPU资源释放
```

### Q2: Conda环境创建失败
```bash
# 检查磁盘空间
df -h /tmp

# 清理临时文件
rm -rf /tmp/miniconda3
rm -f /tmp/Miniconda3-latest-Linux-x86_64.sh
```

### Q3: GPU不可用
```bash
# 在作业脚本中添加诊断
echo $CUDA_VISIBLE_DEVICES
nvidia-smi -L
python -c "import torch; print(torch.cuda.is_available())"
```

---

## 🚀 进阶技巧

### 1. 使用不同的GPU
```bash
# 指定A100-40GB
#SBATCH --gpus=a100-40:1

# 指定H100-96GB
#SBATCH --gpus=h100-96:1
```

### 2. 多GPU训练
```bash
#SBATCH --gpus=2
# 在Python中使用 DataParallel 或 DistributedDataParallel
```

### 3. 长时间作业
```bash
#SBATCH --partition=gpu-long
#SBATCH --time=2-00:00:00  # 2天
```

### 4. 交互式调试
```bash
# 申请交互式session（如果支持）
salloc --partition=gpu --gpus=1 --time=1:00:00
```

---

## 📝 总结

### 核心流程
1. **准备**: 创建项目目录和文件
2. **配置**: 编写environment.yml定义依赖
3. **编码**: 编写训练脚本
4. **提交**: 使用sbatch提交作业
5. **监控**: 使用squeue和tail查看进度
6. **结果**: 检查输出文件

### 关键点
- ✅ 使用YAML文件管理环境
- ✅ 在/tmp安装Conda（速度快）
- ✅ 使用sbatch提交作业
- ✅ 实时监控输出
- ✅ 妥善管理GPU资源

### 下一步
- 尝试更复杂的模型
- 使用TensorBoard监控训练
- 探索多GPU训练
- 优化数据加载pipeline

---

**完成！** 现在你已经掌握了从零开始在NUS SoC集群上运行ML作业的完整流程！ 🎉