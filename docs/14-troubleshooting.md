# 故障排除指南

**更新日期**: 2025-08-27  
**基于**: 实际测试经验和已验证的解决方案

本指南涵盖NUS SoC GPU集群上常见问题的诊断和解决方法，特别关注YAML conda工作流程中的问题。

## 🔧 Conda环境问题

### 问题1: Conda安装速度极慢
**症状**: conda环境创建卡在"Solving environment"超过10分钟

**原因**: NFS网络存储对大量小文件的I/O性能差

**解决方案**:
```bash
# ✅ 使用/tmp本地存储安装conda (推荐)
cd /tmp
bash Miniconda3-latest-Linux-x86_64.sh -b -p /tmp/miniconda3

# ✅ 或使用更快的mamba
wget -q https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
bash Miniforge3-Linux-x86_64.sh -b -p /tmp/miniforge3
export PATH="/tmp/miniforge3/bin:$PATH"
mamba env create -f environment.yml  # 2-3倍速度提升
```

### 问题2: CUDA版本不匹配
**症状**: 
```
RuntimeError: CUDA runtime version mismatch
AssertionError: Torch not compiled with CUDA support
```

**解决方案**:
```yaml
# ✅ 在environment.yml中明确指定CUDA版本
dependencies:
  - pytorch
  - pytorch-cuda=12.1  # 明确指定版本
  - torchvision
```

**验证**:
```python
import torch
print(f"PyTorch: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
```

### 问题3: 包版本冲突
**症状**: `The following packages are incompatible`

**解决方案**:
```yaml
# ✅ 使用正确的channel优先级
channels:
  - pytorch      # 最高优先级
  - nvidia
  - conda-forge
  - defaults     # 最低优先级

dependencies:
  - python=3.11  # 明确指定Python版本
  - pytorch::pytorch  # 指定来源channel
```

## 🎮 GPU相关问题

### 问题4: GPU内存不足
**症状**: `RuntimeError: CUDA out of memory`

**解决方案**:
```python
# ✅ 清理GPU缓存
import torch
torch.cuda.empty_cache()

# ✅ 减小batch size
batch_size = 32  # 从64减到32

# ✅ 启用gradient checkpointing
model.gradient_checkpointing_enable()

# ✅ 使用混合精度
from torch.cuda.amp import autocast, GradScaler
scaler = GradScaler()
```

### 问题5: GPU未被识别
**症状**: `torch.cuda.is_available()` 返回 `False`

**诊断**:
```bash
# 检查GPU分配
echo $CUDA_VISIBLE_DEVICES

# 检查nvidia-smi
nvidia-smi

# 检查SBATCH配置
#SBATCH --gpus=a100-40:1  # 确保正确指定GPU
```

**解决方案**:
```bash
# ✅ 确保作业脚本中正确请求GPU
#SBATCH --partition=gpu
#SBATCH --gpus=a100-40:1

# ✅ 验证环境
python -c "
import torch
if torch.cuda.is_available():
    print('GPU available')
    print(f'Device count: {torch.cuda.device_count()}')
    print(f'Current device: {torch.cuda.current_device()}')
else:
    print('No GPU available - check SBATCH settings')
"
```

## 📁 存储和文件问题

### 问题6: 权限被拒绝
**症状**: `Permission denied` 或 `cannot access`

**解决方案**:
```bash
# ✅ 检查文件权限
ls -la script.sh

# ✅ 添加执行权限
chmod +x script.sh

# ✅ 确保目录路径正确
ls -la /path/to/your/project/
```

### 问题7: 存储空间不足
**症状**: `No space left on device`

**诊断**:
```bash
# 检查配额使用
du -sh ~/
du -sh /mnt/scratch/z/zongminy/

# 检查可用空间
df -h /home
df -h /mnt/scratch
```

**解决方案**:
```bash
# ✅ 清理缓存
conda clean --all
rm -rf ~/.cache/*
rm -rf ~/.conda/pkgs/*

# ✅ 使用/tmp进行临时操作
cd /tmp  # 而不是在home目录
```

### 问题8: 文件传输速度慢
**症状**: 复制大文件到NFS存储很慢

**解决方案**:
```bash
# ✅ 使用tar压缩传输
tar -czf data.tar.gz large_directory/
cp data.tar.gz /target/location/
cd /target/location && tar -xzf data.tar.gz

# ✅ 在/tmp中处理大文件
cd /tmp  # 使用本地高速存储
```

## 🔄 作业提交问题

### 问题9: 作业被立即终止
**症状**: 作业状态显示`FAILED`或`CANCELLED`

**诊断**:
```bash
# 检查作业详情
sacct -j <job_id>
scontrol show job <job_id>

# 查看错误日志
cat slurm-<job_id>.out
```

**常见原因和解决方案**:
```bash
# ✅ 检查时间限制
#SBATCH --time=02:00:00  # 确保时间足够

# ✅ 检查内存要求
#SBATCH --mem=16G  # 如果需要更多内存

# ✅ 检查脚本语法
bash -n script.sh  # 语法检查
```

### 问题10: 作业一直等待
**症状**: 作业状态为`PENDING`很长时间

**诊断**:
```bash
squeue -j <job_id> -o "%i %P %j %u %T %M %D %R"
sinfo  # 检查可用资源
```

**解决方案**:
```bash
# ✅ 检查资源需求是否合理
#SBATCH --gpus=a100-40:1    # 而不是请求多个GPU
#SBATCH --time=02:00:00     # 合理的时间限制

# ✅ 考虑使用不同GPU类型
#SBATCH --gpus=v100:1       # V100可能更容易获得
```

## 🐍 Python代码问题

### 问题11: 导入错误
**症状**: `ModuleNotFoundError: No module named 'xxx'`

**诊断**:
```bash
# 确认环境激活
conda list | grep package_name
python -c "import sys; print(sys.executable)"
```

**解决方案**:
```bash
# ✅ 确保正确激活环境
conda activate your_env_name
which python  # 应该指向conda环境

# ✅ 安装缺失包
conda install missing_package
# 或
pip install missing_package
```

### 问题12: 训练速度慢
**症状**: GPU利用率低，训练比预期慢

**解决方案**:
```python
# ✅ 启用性能优化
torch.backends.cudnn.benchmark = True

# ✅ 优化数据加载
train_loader = DataLoader(
    dataset, 
    batch_size=64,
    num_workers=4,        # 多进程加载
    pin_memory=True,      # GPU内存固定
    persistent_workers=True
)

# ✅ 使用/tmp进行数据I/O
import tempfile
with tempfile.TemporaryDirectory(dir='/tmp') as tmp_dir:
    # 在高速存储中处理数据
    pass
```

## 🔍 调试工具和方法

### 交互式调试
```bash
# 获得交互式GPU节点
srun --gpus=1 --pty bash

# 在交互模式下测试
python -c "import torch; print(torch.cuda.is_available())"
```

### 监控工具
```bash
# 实时查看作业输出
tail -f slurm-12345.out

# GPU使用监控
watch nvidia-smi

# 系统资源监控
htop
```

### 环境验证脚本
```python
#!/usr/bin/env python3
"""环境验证脚本 - 复制到你的项目中使用"""

def verify_environment():
    print("=== 环境验证 ===")
    
    # Python版本
    import sys
    print(f"Python: {sys.version}")
    
    # PyTorch
    try:
        import torch
        print(f"PyTorch: {torch.__version__}")
        print(f"CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"GPU: {torch.cuda.get_device_name(0)}")
            print(f"CUDA version: {torch.version.cuda}")
    except ImportError:
        print("❌ PyTorch not installed")
    
    # 核心包
    packages = ['numpy', 'matplotlib', 'pandas', 'sklearn']
    for pkg in packages:
        try:
            module = __import__(pkg)
            version = getattr(module, '__version__', 'unknown')
            print(f"✅ {pkg}: {version}")
        except ImportError:
            print(f"❌ {pkg}: not installed")
    
    print("=== 验证完成 ===")

if __name__ == "__main__":
    verify_environment()
```

## 📋 常见错误代码速查

| 错误代码 | 含义 | 解决方案 |
|---------|------|----------|
| `Exit code 1` | 一般错误 | 检查脚本语法和权限 |
| `Exit code 125` | Docker/容器错误 | 非容器环境，忽略 |
| `Exit code 127` | 命令未找到 | 检查PATH设置 |
| `OOM` | 内存不足 | 减少batch size或申请更多内存 |
| `TIMEOUT` | 作业超时 | 增加时间限制 |

## 💡 预防性最佳实践

1. **测试新环境**: 先在小数据上测试
2. **渐进式开发**: 从最小环境开始，逐步添加包
3. **监控资源**: 定期检查存储和GPU使用
4. **备份配置**: 保存成功的environment.yml
5. **文档记录**: 记录遇到的问题和解决方案

## 🆘 获取帮助

### 自助诊断清单
- [ ] 检查SBATCH参数是否正确
- [ ] 验证environment.yml语法
- [ ] 确认项目路径存在
- [ ] 检查文件权限
- [ ] 验证GPU分配

### 联系支持
如果问题仍然存在：
1. 收集错误信息（job ID, 错误日志）
2. 提供environment.yml和作业脚本
3. 说明尝试过的解决方案
4. 联系SoC IT支持

---

**提示**: 90%的问题可以通过使用验证过的模板避免。建议从`~/doc/examples/`开始！

**最后更新**: 2025-08-27 - 基于Job 80516成功经验