#!/bin/bash
#SBATCH --job-name=h100-training
#SBATCH --partition=gpu
#SBATCH --gpus=h100-96:1
#SBATCH --time=04:00:00
#SBATCH --output=%x-%j.out

# H100-96GB Job Template
# Optimized for large-scale deep learning training

echo "=== H100 Training Job ==="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "GPU: $CUDA_VISIBLE_DEVICES"
echo "Start time: $(date)"

# H100 optimizations
export CUDA_VISIBLE_DEVICES=0
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:256
export NCCL_P2P_DISABLE=1  # For multi-GPU if needed

# Set project directory (CHANGE THIS)
PROJECT_DIR="/home/z/zongminy/workspace/projects/your-project"
cd $PROJECT_DIR

# Install conda in /tmp for speed
echo "=== Setting up Conda Environment ==="
cd /tmp
if [ ! -f "Miniforge3-Linux-x86_64.sh" ]; then
    echo "Downloading Miniforge (faster than Miniconda)..."
    wget -q https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
fi

echo "Installing Miniforge..."
bash Miniforge3-Linux-x86_64.sh -b -p /tmp/miniforge3

# Initialize conda/mamba
export PATH="/tmp/miniforge3/bin:$PATH"
eval "$(/tmp/miniforge3/bin/conda shell.bash hook)"

# Create environment from YAML using mamba (faster)
echo "Creating environment with mamba..."
mamba env create -f $PROJECT_DIR/environment.yml

# Activate environment (CHANGE ENV NAME if needed)
echo "Activating environment..."
conda activate dl-full

# GPU verification
echo "=== GPU Verification ==="
python -c "
import torch
print(f'PyTorch: {torch.__version__}')
print(f'CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'GPU: {torch.cuda.get_device_name(0)}')
    print(f'Memory: {torch.cuda.get_device_properties(0).total_memory/1e9:.1f}GB')
    print(f'H100 tensor cores: {torch.cuda.get_device_capability(0)}')
"

# Enable optimizations for H100
echo "=== Enabling H100 Optimizations ==="
python -c "
import torch
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True
print('TF32 enabled for H100')
"

# Run training (CHANGE SCRIPT NAME)
echo "=== Starting Training ==="
cd $PROJECT_DIR
python train.py

echo "=== Job completed at $(date) ==="