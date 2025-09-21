# Environment Test Guide

## Purpose
This guide walks you through testing your environment and GPU access on the NUS SoC compute cluster.

## Quick Test

### Step 1: Submit the Basic GPU Test Job
```bash
cd ~/workspace/jobs
sbatch gpu-test-job.sh
```

### Step 2: Monitor Your Job
```bash
# Check job status
squeue -u zongminy

# View job output (replace JOBID with your actual job ID)
tail -f gpu-test-JOBID.out
```

### Step 3: Review Results
The test job will check:
- ✅ Node and system information
- ✅ GPU detection and specifications  
- ✅ CUDA installation and version
- ✅ Python environment
- ✅ Available ML packages
- ✅ Storage and environment setup

## Expected Results

### Successful Output Should Include:
```
=== GPU Information ===
NVIDIA-SMI Output:
[GPU information display]

GPU Details:
[GPU specifications]

✓ GPU detected: [GPU Name]
✓ CUDA available
```

### Common Issues and Solutions:

#### Issue: "nvidia-smi not available"
- **Cause**: You're on a login node or CPU-only node
- **Solution**: Make sure you requested a GPU with `--gpus=1`

#### Issue: "CUDA not available in PyTorch"
- **Cause**: PyTorch not installed or wrong version
- **Solution**: Follow the framework installation guide

#### Issue: Job stays in PD (pending) state
- **Cause**: No GPU resources available or quota exceeded
- **Solutions**: 
  - Wait for resources to become available
  - Try a different GPU type: `--gpus=nv:1` or `--gpus=a100:1`
  - Check your job limits: `sacctmgr list associations user=$USER`

## Understanding the Output

### GPU Types You Might See:
- **H100 (96GB/47GB)**: Latest generation, best for large models
- **A100 (40GB/80GB)**: Excellent for most deep learning tasks
- **V100**: Good performance, lower memory
- **T4**: Entry-level, good for inference and small models

### Memory Specifications:
- Check the "memory.total" in the GPU details
- Plan your batch sizes based on available GPU memory
- Remember: OS and CUDA take some memory too

## Next Steps
Once your environment test passes:
1. ✅ Proceed to install PyTorch/TensorFlow
2. ✅ Test different GPU types for performance comparison
3. ✅ Set up your development environment

## Troubleshooting
If tests fail, check:
- Job output files for detailed error messages
- Cluster status with `sinfo` 
- Your job limits with `sacctmgr list associations user=$USER`
- Contact support if hardware issues suspected