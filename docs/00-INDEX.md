# 📚 NUS SoC GPU集群文档索引

**创建时间**: 2025-09-21
**状态**: 完整可用

## 🚀 快速开始

### 新用户必读
1. [README.md](README.md) - 总体概览
2. [01-accessing-compute-cluster.md](01-accessing-compute-cluster.md) - 如何连接到集群
3. [05-slurm-quick-start.md](05-slurm-quick-start.md) - Slurm作业系统快速入门
4. [11-yaml-conda-workflow.md](11-yaml-conda-workflow.md) - ⭐ **推荐的ML工作流程**

### 快速参考
- [13-quick-reference.md](13-quick-reference.md) - 常用命令速查表
- [examples/](examples/) - 可直接使用的代码模板

---

## 📖 文档分类

### 1️⃣ 基础设施 (Infrastructure)
- [01-accessing-compute-cluster.md](01-accessing-compute-cluster.md) - 集群访问方法
- [02-storage.md](02-storage.md) - 存储系统说明
- [04-hardware-configuration.md](04-hardware-configuration.md) - 硬件配置详情

### 2️⃣ GPU使用 (GPU Usage)
- [03-gpu-guide.md](03-gpu-guide.md) - GPU使用指南
- [getting-started/gpu-selection-guide.md](getting-started/gpu-selection-guide.md) - GPU选择策略

### 3️⃣ 作业管理 (Job Management)
- [05-slurm-quick-start.md](05-slurm-quick-start.md) - Slurm快速入门
- [06-slurm-cluster-info.md](06-slurm-cluster-info.md) - 集群信息查询
- [07-policies-and-priority.md](07-policies-and-priority.md) - 调度策略和优先级
- [08-slurm-accounting.md](08-slurm-accounting.md) - 资源记账系统

### 4️⃣ 环境配置 (Environment Setup)
- [09-software.md](09-software.md) - 软件环境管理
- [11-yaml-conda-workflow.md](11-yaml-conda-workflow.md) - ⭐ **YAML驱动的Conda工作流**
- [getting-started/02-framework-installation.md](getting-started/02-framework-installation.md) - 深度学习框架安装

### 5️⃣ 数据管理 (Data Management)
- [12-dataset-management.md](12-dataset-management.md) - 数据集管理最佳实践
- [examples/data-online-example.py](examples/data-online-example.py) - 在线数据集示例
- [examples/data-local-example.py](examples/data-local-example.py) - 本地数据集示例

### 6️⃣ 问题解决 (Troubleshooting)
- [14-troubleshooting.md](14-troubleshooting.md) - 常见问题解决方案
- [10-migration-guide.md](10-migration-guide.md) - 系统迁移指南

### 7️⃣ 实例代码 (Examples)
- [examples/README.md](examples/README.md) - 示例代码说明
- [examples/environment-standard.yml](examples/environment-standard.yml) - 标准环境配置
- [examples/job-a100.sh](examples/job-a100.sh) - A100作业脚本
- [examples/job-h100.sh](examples/job-h100.sh) - H100作业脚本
- [examples/train-template.py](examples/train-template.py) - 训练脚本模板

### 8️⃣ 入门指南 (Getting Started)
- [getting-started/README.md](getting-started/README.md) - 入门指南索引
- [getting-started/01-environment-test.md](getting-started/01-environment-test.md) - 环境测试
- [getting-started/common-commands.md](getting-started/common-commands.md) - 常用命令
- [getting-started/workflow-explained.md](getting-started/workflow-explained.md) - 工作流程详解

---

## 🎯 典型使用场景

### 场景1: 第一次使用集群
1. 阅读 [01-accessing-compute-cluster.md](01-accessing-compute-cluster.md)
2. 学习 [05-slurm-quick-start.md](05-slurm-quick-start.md)
3. 复制 [examples/](examples/) 中的模板
4. 提交第一个作业

### 场景2: 配置ML项目
1. 参考 [11-yaml-conda-workflow.md](11-yaml-conda-workflow.md)
2. 使用 [examples/environment-standard.yml](examples/environment-standard.yml)
3. 选择合适的GPU [03-gpu-guide.md](03-gpu-guide.md)
4. 提交训练作业

### 场景3: 处理大数据集
1. 学习 [12-dataset-management.md](12-dataset-management.md)
2. 理解存储系统 [02-storage.md](02-storage.md)
3. 参考数据处理示例 [examples/data-*.py](examples/)

### 场景4: 调试和优化
1. 查看 [14-troubleshooting.md](14-troubleshooting.md)
2. 了解资源限制 [07-policies-and-priority.md](07-policies-and-priority.md)
3. 优化作业性能 [getting-started/job-optimization-strategies.md](getting-started/job-optimization-strategies.md)

---

## 📊 快速信息

### 存储配额
- **Home**: 500GB (代码、配置)
- **Scratch**: 500GB (大数据集)
- **/tmp**: ~3.2TB/节点 (临时高速缓存)

### GPU资源
- **H100**: 96GB显存，最新最强
- **A100**: 40GB/80GB显存，主力型号
- **V100**: 16GB/32GB显存，经典型号
- **其他**: T4, TITAN系列

### 常用命令
```bash
# 查看可用GPU
sinfo -p gpu

# 提交作业
sbatch script.sh

# 查看队列
squeue -u $USER

# 取消作业
scancel JOB_ID
```

### 推荐工作流程
```bash
# 1. 准备环境文件
cp ~/doc/examples/environment-standard.yml ./

# 2. 准备作业脚本
cp ~/doc/examples/job-a100.sh ./

# 3. 提交作业
sbatch job-a100.sh

# 4. 监控进度
tail -f job-*.out
```

---

## 🔗 相关资源

- **集群主页**: [xlogin1.comp.nus.edu.sg](ssh://xlogin1.comp.nus.edu.sg)
- **支持邮箱**: [待补充]
- **官方文档**: [待补充]

---

**最后更新**: 2025-09-21
**维护者**: zongminy