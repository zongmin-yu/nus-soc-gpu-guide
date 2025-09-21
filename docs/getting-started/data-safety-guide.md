# 数据安全指南：避免数据丢失

## 🔒 数据持久性情况

### ✅ 永久保存（只要账户存在）
- **Home目录** (`~/`): 500GB，持久保存
- **Scratch目录** (`/mnt/scratch/z/zongminy/`): 500GB，持久保存

**重要**：这两个目录 **不会被自动清理**，但是 **不会备份**！

### ❌ 临时存储（会被清理）  
- **计算节点 /tmp**: 作业结束立即清理
- **登录节点 /tmp**: 定期清理
- **缓存目录**: 可能被清理

## ⚠️ 数据丢失风险

### 高风险情况：
1. **硬件故障** - 没有备份，数据永久丢失
2. **误删除** - 没有回收站，删除即丢失
3. **账户过期** - 长期不用可能被清理
4. **磁盘配额超限** - 可能导致数据损坏

### 官方明确说明：
> "Although your cluster home directory is on redundant, distributed storage, **it is not backed up**. You are advised to **perform your own backups** where necessary."

## 🛡️ 数据保护策略

### 1. 分类管理数据

#### 🔴 关键数据（必须备份）
```bash
~/workspace/
├── code/                    # 你的代码 → Git备份
├── results/
│   ├── trained_models/      # 训练好的模型 → 外部备份
│   ├── experiment_logs/     # 实验日志 → 外部备份
│   └── papers_data/         # 论文数据 → 外部备份
└── configs/                 # 配置文件 → Git备份
```

#### 🟡 重要数据（定期备份）
```bash
~/workspace/
├── processed_data/          # 处理后的数据集
├── checkpoints/            # 训练检查点（保留最好的几个）
└── analysis/               # 分析结果
```

#### 🟢 可恢复数据（不用备份）
```bash
~/workspace/
├── cache/                  # 各种缓存
├── temp/                   # 临时文件
└── downloads/              # 下载的公开数据集
```

### 2. 自动备份脚本

#### 每日备份重要代码
```bash
#!/bin/bash
# daily-backup.sh
DATE=$(date +%Y%m%d)
BACKUP_DIR="/mnt/scratch/z/zongminy/backups"

mkdir -p "$BACKUP_DIR"

# 备份代码和配置
tar -czf "$BACKUP_DIR/code_$DATE.tar.gz" ~/workspace/projects/ ~/workspace/jobs/

# 只保留最近7天的备份
find "$BACKUP_DIR" -name "code_*.tar.gz" -mtime +7 -delete

echo "Code backup completed: code_$DATE.tar.gz"
```

#### 实验结果备份
```bash
#!/bin/bash
# backup-results.sh
EXPERIMENT_NAME=$1
if [ -z "$EXPERIMENT_NAME" ]; then
    echo "Usage: $0 <experiment_name>"
    exit 1
fi

BACKUP_DIR="/mnt/scratch/z/zongminy/experiment_backups"
mkdir -p "$BACKUP_DIR"

# 创建实验备份
tar -czf "$BACKUP_DIR/${EXPERIMENT_NAME}_$(date +%Y%m%d_%H%M).tar.gz" \
    ~/workspace/results/$EXPERIMENT_NAME/ \
    ~/workspace/logs/$EXPERIMENT_NAME/

echo "Experiment backup created: ${EXPERIMENT_NAME}_$(date +%Y%m%d_%H%M).tar.gz"
```

### 3. Git版本控制策略

#### 设置代码仓库
```bash
cd ~/workspace/projects/my_project/
git init
git remote add origin https://github.com/yourusername/project.git

# 添加.gitignore
cat > .gitignore << EOF
# 不要提交到Git的文件
*.pyc
__pycache__/
.DS_Store
*.log
checkpoints/
*.model
*.pth
data/
results/
.env
EOF

# 定期提交
git add -A
git commit -m "Update: $(date +%Y%m%d_%H%M)"
git push origin main
```

### 4. 外部备份选项

#### 选项1：SCP到个人服务器
```bash
# 备份到你的个人服务器
scp important_results.tar.gz user@your-server.com:/backups/
```

#### 选项2：云存储同步
```bash
# 安装rclone (如果允许)
pip install --user rclone

# 配置后同步到云端
rclone sync ~/workspace/results/ gdrive:cluster_backups/
```

#### 选项3：定期下载到本地
```bash
# 从本地机器定期同步
rsync -avz zongminy@xlogin.comp.nus.edu.sg:~/workspace/results/ ./cluster_backups/
```

### 5. 智能存储管理

#### 定期清理脚本
```bash
#!/bin/bash
# cleanup-smart.sh

echo "=== 智能清理开始 ==="

# 清理PyTorch缓存
python -c "import torch; torch.hub._get_cache_dir(); import shutil; shutil.rmtree(torch.hub._get_cache_dir(), ignore_errors=True)" 2>/dev/null
echo "✅ 清理了PyTorch Hub缓存"

# 清理HuggingFace缓存（保留最近使用的）
find ~/.cache/huggingface/ -name "*.json" -mtime +30 -delete 2>/dev/null
echo "✅ 清理了30天前的HuggingFace缓存"

# 清理旧的日志文件
find ~/workspace/ -name "*.log" -size +100M -mtime +7 -delete 2>/dev/null  
echo "✅ 清理了大于100MB且7天前的日志"

# 清理临时检查点（保留最新5个）
find ~/workspace/results/ -name "checkpoint_*.pth" | sort | head -n -5 | xargs rm -f 2>/dev/null
echo "✅ 清理了旧的检查点文件"

echo "=== 清理完成 ==="
```

## 🚨 紧急恢复预案

### 数据意外删除
```bash
# 立即停止写入操作
# 联系管理员看是否有快照恢复可能

# 检查回收站（如果有）
ls -la ~/.Trash/ 2>/dev/null || echo "无回收站"

# 检查是否有备份
ls -la /mnt/scratch/z/zongminy/backups/
```

### 存储空间满了
```bash
# 1. 立即清理大文件
find ~ -size +1G -ls | head -10

# 2. 清理缓存
~/workspace/scripts/cleanup-smart.sh

# 3. 移动到scratch
mv ~/workspace/large_dataset/ /mnt/scratch/z/zongminy/
ln -s /mnt/scratch/z/zongminy/large_dataset ~/workspace/
```

## 📋 数据安全清单

每周检查：
- [ ] 重要代码已提交到Git
- [ ] 实验结果已备份到scratch  
- [ ] 大文件已清理或移动
- [ ] 存储使用量 < 80%

每月检查：
- [ ] 关键数据已备份到外部
- [ ] 清理不需要的缓存和临时文件
- [ ] 验证备份文件完整性
- [ ] 更新备份策略

## 💡 最佳实践

1. **永远不要把所有鸡蛋放在一个篮子里**
2. **定期备份，不要等到丢失才后悔**  
3. **使用版本控制管理代码**
4. **重要实验完成后立即备份**
5. **定期清理，保持存储健康**

记住：**集群不提供数据备份，数据安全是你自己的责任！**