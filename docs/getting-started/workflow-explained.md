# 集群工作流程详解

## 🏗️ 集群架构图

```
你的电脑 ──SSH──> 登录节点(xlogin1) ──Slurm──> 计算节点(xgpd1/xgpc0等)
             │                              │
             │ ❌ 没有GPU                    │ ✅ 有GPU
             │ ❌ 不能跑训练                 │ ✅ 可以跑训练  
             │ ✅ 可以写代码                 │ ❌ 不能直接访问
             │ ✅ 可以提交作业                │ ✅ 执行作业
```

## 🎭 角色分工

### 登录节点 (xlogin1) - "前台"
**你现在在这里！**
- 📝 写代码、管理文件
- 📤 提交作业 (`sbatch`)
- 👀 监控作业 (`squeue`)
- ❌ **没有GPU**，不能跑训练

### 计算节点 (xgpd1等) - "后台"
**你的代码实际运行的地方**
- 🚀 执行训练任务
- 💎 有GPU资源
- ❌ **不能直接登录**

## 🔄 完整工作流程

### 1. 在登录节点准备工作
```bash
# 你现在在这里: xlogin1 (登录节点)
cd ~/workspace/projects/my_project/

# 写Python代码
cat > train.py << 'EOF'
import torch
print("训练开始...")
device = torch.device('cuda')
x = torch.randn(1000, 1000, device=device)
# ... 你的训练代码
EOF
```

### 2. 写作业脚本
```bash
# 创建作业脚本
cat > run_training.sh << 'EOF'
#!/bin/bash
#SBATCH --gpus=1                      # 申请1个GPU
#SBATCH --time=02:00:00               # 最长运行2小时

# 激活环境 (环境文件在~/venvs/ml-env/)
source ~/venvs/ml-env/bin/activate

# 运行你的代码
python train.py
EOF
```

### 3. 提交作业
```bash
# 提交给Slurm调度器
sbatch run_training.sh
# Submitted batch job 12345
```

### 4. 监控作业
```bash
# 查看作业状态
squeue -u zongminy
#      JOBID PARTITION     NAME     USER ST       TIME  NODES NODELIST(REASON)
#      12345       gpu run_trai zongminy  R       0:30      1 xgpd1

# 查看输出
tail -f slurm-12345.out
```

## 🤔 为什么不能直接运行？

### 资源隔离设计：
1. **登录节点**: 供所有用户登录、准备工作
   - 如果允许直接跑GPU代码 → 几百个用户抢资源 → 系统崩溃

2. **计算节点**: 专门执行计算任务  
   - 通过调度器分配 → 公平使用 → 系统稳定

### 类比：
就像去银行：
- **大厅(登录节点)**: 填表、排队、咨询
- **柜台(计算节点)**: 实际办业务
- **叫号系统(Slurm)**: 管理排队顺序

## 🚀 实际操作对比

### ❌ 你想做的 (个人服务器的习惯):
```bash
ssh cluster-login-node
conda activate ml-env
python train.py              # ❌ 没有GPU
```

### ✅ 正确的做法:
```bash
ssh cluster-login-node
# 写作业脚本
cat > job.sh << 'EOF'
#!/bin/bash
#SBATCH --gpus=1
source ~/venvs/ml-env/bin/activate    # 环境在home目录
python train.py                       # 在有GPU的节点运行
EOF
sbatch job.sh                         # 提交作业
squeue -u $USER                       # 监控状态
```

## 💡 环境管理的实际情况

### 环境文件位置：
```bash
~/venvs/ml-env/              # ✅ 在你的home目录
├── bin/python               # Python解释器  
├── lib/python3.12/site-packages/
│   ├── torch/              # PyTorch
│   └── numpy/              # 其他包
└── pyvenv.cfg              # 环境配置
```

### 环境使用方式：
```bash
# ✅ 可以在登录节点激活查看
source ~/venvs/ml-env/bin/activate
pip list                    # 查看安装的包

# ❌ 但不能在登录节点用GPU
python -c "import torch; print(torch.cuda.is_available())"  # False

# ✅ 在作业脚本中可以用GPU
#SBATCH --gpus=1
source ~/venvs/ml-env/bin/activate
python gpu_code.py          # True!
```

## 🎯 适应要点

### 心态调整：
1. **环境管理**：和个人服务器一样，都在home目录
2. **代码执行**：需要通过作业系统"申请"GPU资源
3. **实时性**：不是立即执行，需要排队等待

### 操作调整：
| 个人服务器 | 集群环境 | 说明 |
|------------|----------|------|
| `python train.py` | `sbatch job.sh` | 执行方式不同 |
| 直接看输出 | 查看.out文件 | 输出方式不同 |
| Ctrl+C停止 | `scancel JOBID` | 停止方式不同 |
| 实时调试 | 提交小作业测试 | 调试方式不同 |

## 🚀 快速上手建议

1. **先提交演示作业**：
   ```bash
   cd ~/workspace/jobs
   sbatch demo-difference.sh    # 看看GPU环境长什么样
   ```

2. **从小项目开始**：
   - 5分钟的小测试
   - 逐步增加复杂度

3. **熟悉监控命令**：
   ```bash
   squeue -u zongminy          # 我的作业
   sinfo -p gpu               # GPU可用性
   ```

记住：**环境在家里，计算在远方！**