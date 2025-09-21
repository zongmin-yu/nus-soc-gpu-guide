# GPU Selection Guide

## Available GPU Types

### H100 (Premium Hardware) 🚀
- **Memory**: 96GB / 47GB (MIG partitioned)
- **Performance**: ~600 TFLOPS (FP16)
- **Best for**: 
  - Large language models (70B+ parameters)
  - High-resolution image generation
  - Complex multi-modal models
  - Production inference at scale
- **Cost**: Most expensive (30 units/hour in gpu-long)
- **Availability**: Limited (20 nodes total)

### A100 (High Performance) ⚡
- **Memory**: 80GB / 40GB
- **Performance**: ~300 TFLOPS (FP16) 
- **Best for**:
  - Large models (7B-70B parameters)
  - Computer vision with large datasets
  - Multi-GPU distributed training
  - Research and development
- **Cost**: Moderate (15 units/hour for 80GB)
- **Availability**: Good (30-40 nodes)

### TITAN V (Balanced) ⚖️
- **Memory**: 12GB
- **Performance**: ~100 TFLOPS (FP16)
- **Best for**:
  - Medium models (up to 7B parameters)
  - Computer vision tasks
  - Experimentation and prototyping
  - Learning and development
- **Cost**: Standard (4 units/hour)
- **Availability**: Good

### Tesla V100 / T4 (Entry Level) 💡
- **Memory**: 16GB / 16GB
- **Performance**: ~100 TFLOPS / ~65 TFLOPS
- **Best for**:
  - Small to medium models
  - Fine-tuning pre-trained models
  - Inference tasks
  - Educational purposes
- **Cost**: Standard (4 units/hour)
- **Availability**: Excellent

## Selection Matrix

| Use Case | Recommended GPU | Alternative | Justification |
|----------|----------------|-------------|---------------|
| Learning PyTorch | V100, T4 | TITAN V | Cost-effective, sufficient performance |
| Small models (<1B params) | V100, T4 | TITAN V | Memory and performance adequate |
| Medium models (1B-7B) | TITAN V, A100-40 | V100 | Need more memory |
| Large models (7B-70B) | A100-80, H100-47 | A100-40 | High memory requirement |
| Massive models (>70B) | H100-96 | A100-80 | Requires maximum memory |
| Computer Vision | TITAN V, A100 | V100 | Good memory/performance balance |
| NLP/Transformers | A100, H100 | TITAN V | Memory-intensive workloads |
| Multi-GPU training | A100, H100 | - | Best inter-GPU communication |
| Inference serving | T4, V100 | TITAN V | Cost-effective for production |

## Request Syntax

### Specific GPU Type:
```bash
#SBATCH --gpus=h100-96:1        # H100 96GB
#SBATCH --gpus=h100-47:1        # H100 47GB (MIG)
#SBATCH --gpus=a100-80:1        # A100 80GB  
#SBATCH --gpus=a100-40:1        # A100 40GB
#SBATCH --gpus=nv:1             # Any NVIDIA (V100, TITAN V, T4)
```

### By CUDA Capability:
```bash
#SBATCH --gpus=1 -C cuda90      # H100 (latest)
#SBATCH --gpus=1 -C cuda80      # A100
#SBATCH --gpus=1 -C cuda75      # TITAN RTX, T4
#SBATCH --gpus=1 -C cuda70      # V100, TITAN V
```

### Flexible Request:
```bash
# Try multiple GPU types (submit separate jobs)
sbatch -J myjob --gpus=a100-40:1 script.sh
sbatch -J myjob --gpus=a100-80:1 script.sh  
sbatch -J myjob --gpus=h100-47:1 script.sh
```

## Performance Expectations

### Matrix Multiplication (FP16, 8192x8192):
- **H100**: ~5-10ms (Tensor Cores optimized)
- **A100**: ~10-20ms  
- **TITAN V**: ~30-50ms
- **V100/T4**: ~50-100ms

### Model Loading Times (7B parameters):
- **H100 (96GB)**: ~30 seconds
- **A100 (80GB)**: ~45 seconds
- **A100 (40GB)**: ~60 seconds (might need optimizations)
- **TITAN V (12GB)**: May not fit without optimizations

## Cost Considerations

### GPU Hours Billing (gpu-long partition):
- **H100-96**: 30 units/hour
- **H100-47**: 18 units/hour  
- **A100-80**: 15 units/hour
- **A100-40**: 10 units/hour
- **Others**: 6 units/hour

### Optimization Tips:
1. **Develop on cheaper GPUs** (V100, T4)
2. **Scale up for training** (A100, H100)
3. **Use appropriate precision** (FP16, INT8 when possible)
4. **Batch jobs efficiently** to maximize GPU utilization

## Queue Strategy

### For Immediate Access:
1. **V100, T4** - Usually available
2. **TITAN V** - Good availability  
3. **A100-40** - Moderate wait times

### For Best Performance:
1. **H100-96** - May need to wait, best for critical workloads
2. **A100-80** - Balance of performance and availability
3. **H100-47** - Good compromise

### Multiple Submissions:
```bash
# Submit multiple jobs with different GPU types
sbatch -J experiment --gpus=nv:1 script.sh        # Fast queue
sbatch -J experiment --gpus=a100-40:1 script.sh   # Medium queue  
sbatch -J experiment --gpus=h100-47:1 script.sh   # Premium queue
```

The first one to start will cancel the others (if configured properly).

## Monitoring and Debugging

### Check GPU Utilization:
```bash
# During job execution
watch -n 1 nvidia-smi

# Check specific metrics
nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.total --format=csv
```

### Memory Usage Optimization:
```python
# PyTorch memory management
import torch
torch.cuda.empty_cache()              # Clear cache
torch.cuda.memory_summary()           # Memory debug info
torch.backends.cudnn.benchmark = True # Optimize for consistent input sizes
```

## Best Practices

1. **Start small**: Test on V100/T4 before scaling up
2. **Monitor utilization**: Ensure GPUs are actually being used
3. **Use appropriate batch sizes**: Maximize memory without OOM
4. **Consider mixed precision**: FP16 for 2x speedup
5. **Profile your code**: Identify bottlenecks before scaling
6. **Plan for queue times**: Premium GPUs may have wait times
7. **Use checkpointing**: Save progress regularly for long jobs

## Common Issues

### "No GPUs found":
- Check job allocation: `echo $CUDA_VISIBLE_DEVICES`
- Verify PyTorch CUDA: `torch.cuda.is_available()`

### Out of Memory (OOM):
- Reduce batch size
- Use gradient accumulation  
- Switch to smaller GPU type for testing
- Enable mixed precision training

### Long queue times:
- Try alternative GPU types
- Use shorter time limits
- Submit during off-peak hours
- Consider using older GPU generations