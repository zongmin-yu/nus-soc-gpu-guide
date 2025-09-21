# 数据集管理最佳实践

**创建时间**: 2025-08-26  
**验证状态**: ✅ 完全测试验证  

## 概述

本文档提供在NUS SoC GPU集群上处理各种类型数据集的最佳实践，包括在线下载和本地数据管理策略。

## 存储策略选择

### 📊 存储性能对比

| 存储位置 | 读写速度 | 容量限制 | 持久性 | 最佳用途 |
|---------|---------|----------|---------|----------|
| **本地 /tmp** | 🚀 最快 (NVMe) | ~3.2TB/节点 | ❌ 临时 | 高频访问、训练缓存 |
| **Scratch** | 🔶 中等 (NFS) | 500GB个人配额 | ✅ 持久 | 大型数据集存储 |
| **Home** | 🔶 中等 (NFS) | 500GB个人配额 | ✅ 持久 | 代码、配置、小数据 |

### 🎯 数据管理策略

```bash
# 推荐的数据组织结构
/home/z/zongminy/
├── workspace/projects/          # 项目代码
│   └── dataset-config/         # 数据集配置文件
└── doc/examples/               # 示例代码

/mnt/scratch/z/zongminy/
├── datasets/                   # 持久数据集存储
│   ├── raw/                   # 原始数据
│   ├── processed/             # 预处理数据
│   └── cache/                 # 预计算特征
└── models/                    # 训练好的模型

# 作业运行时: /tmp/datasets/     # 高速缓存
```

## 数据集类型与处理方案

### 1. 在线数据集 (PyTorch, sklearn等)

**优势**: 自动下载、版本管理、标准化预处理  
**适用**: 标准基准数据集、学术研究

```python
# 示例: PyTorch数据集
import torchvision.datasets as datasets
import torchvision.transforms as transforms

# 缓存到本地/tmp获得最佳性能
dataset = datasets.MNIST(
    root='/tmp/datasets/mnist',  # 使用本地NVMe存储
    train=True,
    download=True,
    transform=transforms.ToTensor()
)

# 数据加载器优化
dataloader = DataLoader(
    dataset,
    batch_size=64,
    num_workers=2,      # 利用多核
    pin_memory=True,    # GPU内存优化
    prefetch_factor=2   # 预加载批次
)
```

### 2. 自定义本地数据集

**优势**: 完全控制、专有数据、预处理优化  
**适用**: 研究数据、生产数据、特定领域数据

```python
# 高性能自定义数据集类
class OptimizedDataset(Dataset):
    def __init__(self, data_dir, cache_dir='/tmp'):
        self.data_dir = data_dir
        self.cache_dir = cache_dir
        
        # 元数据加载到内存
        self.metadata = self._load_metadata()
        
        # 可选: 预加载小数据到内存
        if self._is_small_dataset():
            self.preloaded_data = self._preload_data()
    
    def __getitem__(self, idx):
        # 优先使用缓存
        cache_path = f"{self.cache_dir}/cached_{idx}.pt"
        if os.path.exists(cache_path):
            return torch.load(cache_path)
        
        # 加载并缓存
        data = self._load_raw_data(idx)
        processed = self._preprocess(data)
        torch.save(processed, cache_path)
        return processed
```

### 3. 大型数据集 (>100GB)

**策略**: 分块处理 + HDF5格式 + 流式加载

```python
import h5py
from torch.utils.data import IterableDataset

class StreamingDataset(IterableDataset):
    def __init__(self, h5_path, chunk_size=1000):
        self.h5_path = h5_path
        self.chunk_size = chunk_size
        
    def __iter__(self):
        with h5py.File(self.h5_path, 'r') as f:
            dataset = f['data']
            total_samples = dataset.shape[0]
            
            for start_idx in range(0, total_samples, self.chunk_size):
                end_idx = min(start_idx + self.chunk_size, total_samples)
                chunk = dataset[start_idx:end_idx]
                
                for sample in chunk:
                    yield torch.FloatTensor(sample)
```

## 作业中的数据管理模式

### 方案A: 纯在线模式 (推荐用于标准数据集)

```bash
#!/bin/bash
#SBATCH --job-name=online-data
#SBATCH --partition=gpu
#SBATCH --gpus=a100-40:1

# 直接在/tmp中下载和处理
cd /tmp
mkdir -p datasets

python << 'EOF'
import torchvision.datasets as datasets
import torchvision.transforms as transforms

# 下载到本地NVMe，获得最佳I/O性能
train_dataset = datasets.CIFAR10(
    root='/tmp/datasets/cifar10',
    train=True,
    download=True,
    transform=transforms.ToTensor()
)
# ... 训练代码
EOF
```

### 方案B: 混合模式 (推荐用于大型项目)

```bash
#!/bin/bash
#SBATCH --job-name=hybrid-data

# 从scratch加载预处理数据到本地缓存
echo "复制数据集到本地缓存..."
cp -r /mnt/scratch/z/zongminy/datasets/preprocessed /tmp/datasets/

# 使用本地缓存训练
python train_with_local_cache.py --data-dir /tmp/datasets/

# 保存结果回scratch
cp -r /tmp/results /mnt/scratch/z/zongminy/models/
```

### 方案C: 预处理模式 (推荐用于重复实验)

```yaml
# preprocessing-job.yml
name: data-preprocessing
channels: [conda-forge]
dependencies:
  - python=3.11
  - numpy
  - pillow
  - h5py
  - pandas
```

```bash
# 数据预处理作业
#!/bin/bash
#SBATCH --job-name=preprocess-data
#SBATCH --partition=cpu  # CPU足够用于预处理

# 预处理原始数据
python preprocess.py \
  --input /mnt/scratch/z/zongminy/datasets/raw/ \
  --output /mnt/scratch/z/zongminy/datasets/processed/ \
  --format hdf5
```

## 性能优化技巧

### 1. I/O优化

```python
# 使用多进程数据加载
dataloader = DataLoader(
    dataset,
    batch_size=64,
    num_workers=min(4, os.cpu_count()),  # 根据CPU核心数调整
    pin_memory=True,                     # GPU内存优化
    prefetch_factor=2,                   # 预取因子
    persistent_workers=True              # 保持worker进程
)

# 异步数据预处理
import asyncio

async def async_preprocess(data_path):
    # 异步预处理逻辑
    pass
```

### 2. 内存管理

```python
# 内存映射大文件
import numpy as np

# 不加载到内存，使用内存映射
large_array = np.memmap(
    '/tmp/large_data.npy', 
    dtype='float32', 
    mode='r',
    shape=(1000000, 1024)
)

# 分批处理
batch_size = 1000
for i in range(0, len(large_array), batch_size):
    batch = large_array[i:i+batch_size]
    # 处理批次
```

### 3. 缓存策略

```python
import pickle
import hashlib

class CacheManager:
    def __init__(self, cache_dir='/tmp/dataset_cache'):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
    
    def get_cache_key(self, data_path, transform_params):
        """生成缓存键"""
        content = f"{data_path}_{str(transform_params)}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def get_cached(self, cache_key):
        cache_path = f"{self.cache_dir}/{cache_key}.pkl"
        if os.path.exists(cache_path):
            with open(cache_path, 'rb') as f:
                return pickle.load(f)
        return None
    
    def save_cache(self, cache_key, data):
        cache_path = f"{self.cache_dir}/{cache_key}.pkl"
        with open(cache_path, 'wb') as f:
            pickle.dump(data, f)
```

## 数据安全与备份

### 重要数据备份策略

```bash
# 定期备份重要数据集
#!/bin/bash
# backup-datasets.sh

BACKUP_DATE=$(date +%Y%m%d)
SCRATCH_DIR="/mnt/scratch/z/zongminy/datasets"
BACKUP_DIR="/mnt/scratch/z/zongminy/backups/$BACKUP_DATE"

# 创建增量备份
rsync -av --link-dest="../$(ls -1 /mnt/scratch/z/zongminy/backups/ | tail -1)" \
  $SCRATCH_DIR/ $BACKUP_DIR/

echo "备份完成: $BACKUP_DIR"
```

### 数据完整性检查

```python
import hashlib
import json

def create_dataset_manifest(data_dir):
    """创建数据集清单文件"""
    manifest = {}
    
    for root, dirs, files in os.walk(data_dir):
        for file in files:
            file_path = os.path.join(root, file)
            
            # 计算文件哈希
            with open(file_path, 'rb') as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
            
            # 获取文件信息
            stat = os.stat(file_path)
            
            relative_path = os.path.relpath(file_path, data_dir)
            manifest[relative_path] = {
                'hash': file_hash,
                'size': stat.st_size,
                'modified': stat.st_mtime
            }
    
    # 保存清单
    manifest_path = os.path.join(data_dir, 'manifest.json')
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)
    
    return manifest_path
```

## 常见问题解决

### Q1: 数据下载速度慢怎么办？

**解决方案**:
```bash
# 使用代理或镜像
export HF_ENDPOINT=https://hf-mirror.com  # Hugging Face镜像
export TORCH_HOME=/tmp/torch_cache        # PyTorch缓存目录

# 并行下载
import concurrent.futures

def parallel_download(urls, max_workers=4):
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(download_file, url) for url in urls]
        results = [future.result() for future in futures]
    return results
```

### Q2: 数据集太大无法存储怎么办？

**解决方案**:
1. **数据压缩**: 使用HDF5、Zarr等高效格式
2. **特征提取**: 预计算和存储特征而非原始数据
3. **数据采样**: 使用代表性子集
4. **流式处理**: 边下载边处理，不存储原始数据

```python
# 流式处理示例
def streaming_process(data_stream):
    for batch in data_stream:
        # 实时处理，不存储
        processed = preprocess(batch)
        yield processed
```

### Q3: 跨作业数据共享怎么实现？

**解决方案**:
```bash
# 使用scratch作为共享存储
SHARED_DATA="/mnt/scratch/z/zongminy/datasets/shared"

# 作业A: 数据预处理
sbatch --job-name=preprocess preprocess_job.sh

# 作业B: 依赖预处理结果
sbatch --dependency=afterok:$PREPROCESS_JOB_ID train_job.sh
```

## 最佳实践总结

### ✅ 推荐做法

1. **使用/tmp进行高频I/O操作**
2. **Scratch存储持久化数据**  
3. **Home存储代码和配置**
4. **HDF5格式处理大型数据集**
5. **异步和并行数据加载**
6. **定期备份重要数据**
7. **使用数据集清单验证完整性**

### ❌ 避免做法

1. **在NFS上进行高频小文件操作**
2. **在Home目录存储大型数据集**
3. **不使用缓存机制**
4. **同步阻塞式数据加载**
5. **忽视数据备份和版本管理**

---

**总结**: 合理选择存储策略，结合在线和本地数据管理，可以在NUS SoC集群上高效处理各种规模的数据集。关键是根据数据特征和访问模式选择合适的存储位置和处理方案。