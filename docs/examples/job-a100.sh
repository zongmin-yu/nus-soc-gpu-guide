#!/bin/bash
#SBATCH --job-name=a100-training
#SBATCH --partition=gpu
#SBATCH --gpus=a100-40:1
#SBATCH --time=02:00:00
#SBATCH --output=%x-%j.out

# A100-40GB Job Template
# Optimized for standard deep learning training

echo "=== A100 Training Job ==="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "GPU: $CUDA_VISIBLE_DEVICES"
echo "Start time: $(date)"

# Set project directory (CHANGE THIS)
PROJECT_DIR="/home/z/zongminy/workspace/projects/your-project"
cd $PROJECT_DIR

# Install conda in /tmp for speed
echo "=== Setting up Conda Environment ==="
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

# Create environment from YAML
echo "Creating environment from YAML..."
conda env create -f $PROJECT_DIR/environment.yml

# Activate environment (CHANGE ENV NAME if needed)
echo "Activating environment..."
conda activate ml-standard

# GPU verification
echo "=== GPU Verification ==="
python -c "
import torch
print(f'PyTorch: {torch.__version__}')
print(f'CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'GPU: {torch.cuda.get_device_name(0)}')
    print(f'Memory: {torch.cuda.get_device_properties(0).total_memory/1e9:.1f}GB')
"

# Run training (CHANGE SCRIPT NAME)
echo "=== Starting Training ==="
cd $PROJECT_DIR
python train.py

echo "=== Job completed at $(date) ==="