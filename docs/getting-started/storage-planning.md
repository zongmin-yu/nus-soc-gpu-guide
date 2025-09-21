# 存储规划：1TB如何应对各种项目

## 📊 常见数据集大小参考

### 计算机视觉
| 数据集 | 大小 | 建议存储位置 |
|--------|------|-------------|
| CIFAR-10/100 | 170MB/170MB | Home |
| MNIST | 60MB | Home |
| ImageNet (完整) | 150GB | Scratch |
| COCO 2017 | 25GB | Home/Scratch |
| Places365 | 105GB | Scratch |
| Open Images | 500GB+ | 需要分批处理 |

### 自然语言处理  
| 数据集 | 大小 | 建议存储位置 |
|--------|------|-------------|
| GLUE基准 | 1GB | Home |
| SQuAD | 100MB | Home |
| CommonCrawl (部分) | 50-200GB | Scratch |
| Wikipedia dump | 20GB压缩 | Scratch |
| BookCorpus | 4GB | Home |
| C4 (完整) | 800GB+ | 需要分批/流式处理 |

### 预训练模型
| 模型类型 | 大小范围 | 建议存储 |
|----------|----------|----------|
| BERT-base | 440MB | Home |
| GPT-2 medium | 1.5GB | Home |
| LLaMA-7B | 13GB | Home |
| LLaMA-13B | 25GB | Home |
| LLaMA-70B | 140GB | Scratch |

## 🎯 1TB的实际应用场景

### 场景1：中小型研究项目 ✅
```
总存储需求: ~300GB
├── 数据集 (ImageNet): 150GB → Scratch
├── 预训练模型 (多个): 30GB → Home  
├── 处理后数据: 50GB → Home
├── 代码和实验结果: 20GB → Home
└── 缓存和临时文件: 50GB → Home
余量: 700GB 充裕！
```

### 场景2：大型语言模型项目 ⚠️
```
总存储需求: ~800GB (需要规划)
├── 训练语料: 200GB → Scratch
├── LLaMA-70B模型: 140GB → Scratch  
├── 微调数据: 50GB → Home
├── 检查点和结果: 300GB → 分散存储
├── 代码和配置: 10GB → Home
余量: 200GB 需要精打细算
```

### 场景3：多模态项目 ❌ (需要优化)
```
总存储需求: 1.5TB+ (超出容量)
├── 视频数据集: 1TB+ → 需要流式处理
├── 文本数据: 100GB → Scratch
├── 多个大模型: 300GB+ → 需要按需下载
解决方案: 分批处理 + 云存储结合
```

## 💡 存储优化策略

### 1. 数据压缩和预处理
```bash
# 压缩大数据集
tar -czf dataset.tar.gz dataset/     # 通常能节省30-50%空间

# 预处理后存储
python preprocess.py --input raw_data/ --output processed_data/ 
rm -rf raw_data/  # 删除原始数据
```

### 2. 分阶段数据管理
```bash
#!/bin/bash
# 训练不同阶段使用不同数据子集

# 阶段1: 小数据集验证概念
cp small_subset/ /tmp/training_data/

# 阶段2: 中等数据集调参
cp medium_subset/ /tmp/training_data/  

# 阶段3: 全数据集最终训练
cp full_dataset/ /tmp/training_data/
```

### 3. 流式数据加载
```python
# PyTorch流式数据加载
from torch.utils.data import DataLoader, Dataset
import tarfile

class StreamingDataset(Dataset):
    def __init__(self, tar_path):
        self.tar_path = tar_path
        # 只加载索引，不解压全部数据
        
    def __getitem__(self, idx):
        # 按需解压和加载单个样本
        pass
```

### 4. 云存储结合方案
```bash
# 大数据集存储在外部，按需下载
wget https://datasets.example.com/batch_001.tar.gz
tar -xzf batch_001.tar.gz -C /tmp/
# 训练这个batch
rm -rf /tmp/batch_001/
# 下载下一个batch
```

## 🔧 实用工具脚本

### 存储监控脚本
```bash
#!/bin/bash
# storage-check.sh
echo "=== Storage Usage Summary ==="
echo "Home directory: $(du -sh ~ | cut -f1) / 500GB"
echo "Scratch directory: $(du -sh /mnt/scratch/z/zongminy/ | cut -f1) / 500GB"
echo ""
echo "=== Largest directories ==="
du -h ~ | sort -hr | head -10
echo ""
echo "=== Available space ==="
df -h ~ | tail -1
df -h /mnt/scratch | tail -1
```

### 数据清理脚本
```bash
#!/bin/bash
# cleanup-storage.sh
echo "Cleaning PyTorch cache..."
python -c "import torch; torch.hub._get_cache_dir(); import shutil; shutil.rmtree(torch.hub._get_cache_dir(), ignore_errors=True)"

echo "Cleaning pip cache..."
pip cache purge 2>/dev/null || true

echo "Cleaning conda cache..."
conda clean --all -y 2>/dev/null || true

echo "Cleaning temp files..."
find ~/workspace -name "*.tmp" -delete
find ~/workspace -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

echo "Storage cleaned!"
```

## 🎯 项目规划建议

### 对于你的项目：

1. **评估数据需求**：
   - 数据集大小？
   - 需要多少个预训练模型？
   - 预期生成多少结果数据？

2. **制定存储策略**：
   - <50GB: 全部放Home
   - 50-200GB: 数据放Scratch，其他放Home
   - 200GB+: 分批处理 + 流式加载

3. **预留安全边界**：
   - 不要用满存储空间
   - 保留20%空间用于临时文件和缓存

4. **定期清理**：
   - 删除不需要的检查点
   - 清理缓存文件
   - 压缩不常用的数据

## 🚀 总结

**1TB存储空间实际上能做很多事情**：
- ✅ 大部分学术研究项目
- ✅ 中等规模的工业项目  
- ✅ 多个小项目并行
- ⚠️ 超大数据集需要策略规划
- ❌ 需要多个100GB+模型同时在线的项目

**关键是合理规划和优化使用方式！**