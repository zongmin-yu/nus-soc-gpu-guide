#!/bin/bash
#SBATCH --job-name=yaml-conda-test
#SBATCH --partition=gpu
#SBATCH --gpus=a100-40:1
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.out

echo "=== YAML Conda Environment Test ==="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "GPU: $CUDA_VISIBLE_DEVICES"
echo "Start time: $(date)"
echo

# Change to project directory 
cd /home/z/zongminy/workspace/projects/yaml-conda-test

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
echo

# Create environment from YAML file
echo "=== Creating environment from YAML ==="
conda env create -f /home/z/zongminy/workspace/projects/yaml-conda-test/environment.yml
echo

# Activate the environment
echo "=== Activating ml-gpu environment ==="
conda activate ml-gpu

echo "Environment info:"
conda info --envs
echo

echo "Installed packages:"
conda list | grep -E "(pytorch|numpy|matplotlib|scikit-learn|pandas)"
echo

# Verify environment
echo "=== Verifying Environment ==="
python -c "
import sys
print(f'Python: {sys.version}')
import torch
print(f'PyTorch: {torch.__version__}')
print(f'CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'GPU: {torch.cuda.get_device_name(0)}')
    print(f'CUDA version: {torch.version.cuda}')
import numpy as np
print(f'NumPy: {np.__version__}')
import matplotlib
print(f'Matplotlib: {matplotlib.__version__}')
import sklearn
print(f'Scikit-learn: {sklearn.__version__}')
import pandas as pd
print(f'Pandas: {pd.__version__}')
"
echo

# Run the training script
echo "=== Running Training Script ==="
python /home/z/zongminy/workspace/projects/yaml-conda-test/train.py

echo
echo "=== Job completed at $(date) ==="