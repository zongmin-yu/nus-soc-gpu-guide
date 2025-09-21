# Framework Installation Guide

## Overview
This guide covers installing PyTorch and other ML frameworks on the NUS SoC cluster using virtual environments.

## Why Virtual Environments?
Ubuntu 24.04 uses "externally managed environments" that prevent system-wide pip installs. Virtual environments are the recommended approach.

## Quick Setup

### Step 1: Install PyTorch Environment
```bash
cd ~/workspace/jobs
sbatch pytorch-venv-install.sh
```

### Step 2: Monitor Installation
```bash
squeue -u zongminy
tail -f pytorch-venv-JOBID.out
```

### Step 3: Activate Environment in Future Jobs
Add to your job scripts:
```bash
source $HOME/venvs/ml-env/bin/activate
```

Or use the convenience script:
```bash
source $HOME/activate-ml-env.sh
```

## What Gets Installed

### Core Packages:
- **PyTorch** with CUDA 12.1 support
- **TorchVision** for computer vision
- **TorchAudio** for audio processing
- **Transformers** for NLP models
- **Datasets** for data loading

### Additional ML Stack:
- NumPy, SciPy, Scikit-learn
- Matplotlib, Seaborn for visualization  
- Pandas for data manipulation
- Jupyter for interactive development

## Environment Structure
```
~/venvs/ml-env/           # Virtual environment
├── bin/
│   ├── python           # Python interpreter
│   ├── pip             # Package installer
│   └── activate        # Activation script
├── lib/python3.12/
│   └── site-packages/  # Installed packages
└── ...

~/activate-ml-env.sh     # Convenience activation script
```

## Usage in Job Scripts

### Basic Template:
```bash
#!/bin/bash
#SBATCH --job-name=my-ml-job
#SBATCH --gpus=1
#SBATCH --time=01:00:00

# Activate ML environment
source $HOME/venvs/ml-env/bin/activate

# Your ML code here
python my_model.py
```

### Verification:
```bash
python -c "import torch; print(f'PyTorch {torch.__version__}, CUDA: {torch.cuda.is_available()}')"
```

## GPU-Specific Testing
Once PyTorch is installed, test different GPU types:

### A100 Test:
```bash
sbatch a100-test-job.sh
```

### H100 Test (Premium):
```bash
sbatch h100-test-job.sh
```

## Managing the Environment

### Check Installed Packages:
```bash
source $HOME/venvs/ml-env/bin/activate
pip list
```

### Install Additional Packages:
```bash
source $HOME/venvs/ml-env/bin/activate
pip install package-name
```

### Update Packages:
```bash
source $HOME/venvs/ml-env/bin/activate  
pip install --upgrade torch torchvision
```

### Environment Size:
The ML environment takes ~2-3GB of storage. Monitor with:
```bash
du -sh ~/venvs/ml-env/
```

## Troubleshooting

### Issue: "Virtual environment not found"
- **Cause**: Installation job failed or incomplete
- **Solution**: Re-run `pytorch-venv-install.sh`

### Issue: "CUDA not available"  
- **Cause**: Wrong PyTorch version or no GPU allocated
- **Solutions**:
  - Ensure job requests GPU: `--gpus=1`
  - Check CUDA version: `nvcc --version`
  - Reinstall with correct CUDA version

### Issue: "Out of disk space"
- **Cause**: Virtual environment + packages exceed quota
- **Solutions**:
  - Clean pip cache: `pip cache purge`  
  - Remove unused packages: `pip uninstall package-name`
  - Use scratch space for temporary files

## Best Practices

1. **Activate in Every Job**: Always source the virtual environment
2. **Pin Package Versions**: For reproducible results
3. **Clean Caches**: Regularly run `pip cache purge`  
4. **Backup Requirements**: Save `pip freeze > requirements.txt`
5. **Test on Small Jobs**: Before running long training jobs

## Next Steps
Once frameworks are installed:
- Test GPU performance across different node types
- Create training job templates
- Set up data loading pipelines
- Configure logging and checkpointing