# Job Submission Optimization Strategies

## Understanding the Queue System

### Queue Philosophy
- **Always submit jobs** - don't wait for resources to become available
- **Queue position matters** - staying in queue gives you priority
- **Fair share system** - your recent usage affects future priority

### Current Priority Factors
1. **Fair Share** (weight: 200,000) - Most important
2. **Job Age** (weight: 1,000) - Time waiting in queue  
3. **Job Size** (weight: 1,000) - Inverse of CPUs requested
4. **Partition** - Base priority per partition
5. **Nice** - Bonus for shorter jobs

## Multi-GPU Strategy

### Submit Multiple Variants
Instead of waiting, submit multiple jobs with different requirements:

```bash
#!/bin/bash
# submit-variants.sh - Submit job to multiple GPU types

JOB_NAME="my-experiment"
SCRIPT="train.py"

echo "Submitting job variants for: $JOB_NAME"

# Submit to different GPU types
sbatch -J "$JOB_NAME" --gpus=nv:1 --time=02:00:00 "$SCRIPT"
sbatch -J "$JOB_NAME" --gpus=a100-40:1 --time=02:00:00 "$SCRIPT" 
sbatch -J "$JOB_NAME" --gpus=h100-47:1 --time=02:00:00 "$SCRIPT"

echo "Jobs submitted. First to start will run."
echo "Cancel others with: scancel -n $JOB_NAME --state=PD"
```

### Auto-Cancel Script in Job
Add this to your job script to cancel remaining jobs:
```bash
# At the start of your job script
scancel -J $SLURM_JOB_NAME --state=PENDING 2>/dev/null || true
```

## Time-Based Optimization

### Short Job Bonuses
- **gpu partition**: +200 points for jobs ≤ 15 minutes
- **gpu-long partition**: +400 points for jobs ≤ 5 hours, +200 for ≤ 1 day

### Strategic Time Requests
```bash
# For testing/debugging
#SBATCH --time=00:15:00    # Gets priority bonus

# For development  
#SBATCH --time=01:00:00    # Reasonable for most tasks

# For training
#SBATCH --time=04:00:00    # Still gets bonus in gpu-long

# For long training
#SBATCH --time=12:00:00    # Full training runs
```

## Resource Request Optimization

### Right-Size Your Requests
Don't over-request resources:

```bash
# Bad - wastes resources
#SBATCH --gpus=1 --cpus-per-task=32 --mem=128G

# Good - appropriate sizing
#SBATCH --gpus=1 --cpus-per-task=8 --mem=32G
```

### Memory Guidelines
| GPU Type | Recommended System RAM |
|----------|----------------------|
| T4/V100 | 16-32GB |
| TITAN V | 32GB |
| A100-40 | 32-64GB |
| A100-80 | 64-128GB |
| H100 | 64-128GB |

## Job Arrays for Parameter Sweeps

### Array Jobs
More efficient than individual submissions:
```bash
#!/bin/bash
#SBATCH --job-name=param-sweep
#SBATCH --array=1-10
#SBATCH --gpus=1
#SBATCH --time=02:00:00

# Activate environment
source ~/venvs/ml-env/bin/activate

# Different parameters based on array index
LEARNING_RATES=(0.001 0.003 0.01 0.03 0.1)
BATCH_SIZES=(16 32 64)

LR_INDEX=$(( ($SLURM_ARRAY_TASK_ID - 1) % ${#LEARNING_RATES[@]} ))
BS_INDEX=$(( ($SLURM_ARRAY_TASK_ID - 1) / ${#LEARNING_RATES[@]} ))

LR=${LEARNING_RATES[$LR_INDEX]}
BS=${BATCH_SIZES[$BS_INDEX]}

python train.py --lr $LR --batch_size $BS --run_id $SLURM_ARRAY_TASK_ID
```

## Dependency Management

### Sequential Jobs
```bash
# Submit dependent jobs
JOB1=$(sbatch --parsable preprocess.sh)
JOB2=$(sbatch --parsable --dependency=afterok:$JOB1 train.sh)  
JOB3=$(sbatch --parsable --dependency=afterok:$JOB2 evaluate.sh)
```

### Conditional Dependencies
```bash
# Only run if preprocessing succeeds
sbatch --dependency=afterok:$JOB1 train.sh

# Run regardless of preprocessing outcome
sbatch --dependency=after:$JOB1 cleanup.sh
```

## Queue Monitoring and Adaptation

### Monitor Queue Status
```bash
#!/bin/bash
# queue-monitor.sh - Monitor queue and adapt strategy

check_queue() {
    local partition=$1
    local gpu_type=$2
    
    # Count pending jobs for this GPU type
    local pending=$(squeue -p $partition --format="%R" --noheader | grep $gpu_type | wc -l)
    echo "$gpu_type: $pending jobs pending"
}

echo "=== Current Queue Status ==="
check_queue gpu "nv"
check_queue gpu "a100-40"  
check_queue gpu "h100"

echo ""
echo "=== Your Fair Share ==="
sshare -u $USER --format=Account,User,FairShare --noheader
```

### Adaptive Submission
```bash
#!/bin/bash
# adaptive-submit.sh - Submit based on queue conditions

# Check queue length for different GPU types
NV_PENDING=$(squeue -p gpu --format="%R" --noheader | grep "nv\|gres" | wc -l)
A100_PENDING=$(squeue -p gpu --format="%R" --noheader | grep "a100" | wc -l)

echo "NV GPUs: $NV_PENDING pending jobs"
echo "A100 GPUs: $A100_PENDING pending jobs"

if [ $NV_PENDING -lt 10 ]; then
    echo "Submitting to NV queue (low contention)"
    sbatch --gpus=nv:1 my_job.sh
elif [ $A100_PENDING -lt 5 ]; then
    echo "Submitting to A100 queue (moderate contention)"
    sbatch --gpus=a100-40:1 my_job.sh
else
    echo "All queues busy, submitting to fastest available"
    sbatch --gpus=1 my_job.sh  # Let scheduler decide
fi
```

## Checkpointing Strategy

### Resume-Aware Jobs
```bash
#!/bin/bash
#SBATCH --job-name=resumable-training
#SBATCH --gpus=1 
#SBATCH --time=02:00:00

source ~/venvs/ml-env/bin/activate

CHECKPOINT_DIR="$HOME/workspace/results/checkpoints"
mkdir -p "$CHECKPOINT_DIR"

# Check for existing checkpoint
if [ -f "$CHECKPOINT_DIR/latest.pt" ]; then
    echo "Resuming from checkpoint..."
    python train.py --resume_from "$CHECKPOINT_DIR/latest.pt"
else
    echo "Starting new training..."
    python train.py --checkpoint_dir "$CHECKPOINT_DIR"
fi
```

### Auto-Resubmission
```bash
#!/bin/bash
# At end of job script, if not completed:
if [ ! -f "training_completed.flag" ]; then
    echo "Training incomplete, resubmitting..."
    sbatch $0  # Resubmit this script
fi
```

## Efficient Resource Usage

### Use Local Storage for I/O
```bash
# Copy data to node-local storage
WORK_DIR="/tmp/job_${SLURM_JOB_ID}"
mkdir -p "$WORK_DIR"
cp -r ~/workspace/data/* "$WORK_DIR/"

# Run training with fast local I/O
python train.py --data_dir "$WORK_DIR"

# Copy results back
cp "$WORK_DIR"/results/* ~/workspace/results/
rm -rf "$WORK_DIR"
```

### Multi-Node Considerations
```bash
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=1
#SBATCH --gpus-per-node=1

# Use for multi-GPU distributed training
python -m torch.distributed.launch \
    --nproc_per_node=1 \
    --nnodes=$SLURM_NNODES \
    --node_rank=$SLURM_NODEID \
    --master_addr=$(scontrol show hostname $SLURM_NODELIST | head -n1) \
    train.py
```

## Best Practices Summary

1. **Submit early and often** - don't wait for "perfect" conditions
2. **Use appropriate time limits** - get priority bonuses
3. **Right-size resource requests** - don't waste resources
4. **Monitor your fair share** - understand your priority
5. **Use job arrays** for parameter sweeps
6. **Implement checkpointing** for long jobs
7. **Use local storage** for I/O intensive tasks
8. **Submit multiple variants** for faster queue times
9. **Clean up after jobs** - remove temporary files
10. **Monitor and adapt** - adjust strategy based on queue conditions

## Common Mistakes to Avoid

❌ Waiting for specific GPU types to become available  
❌ Over-requesting resources (CPUs, memory)  
❌ Not using appropriate time limits  
❌ Submitting jobs one at a time for parameter sweeps  
❌ Not implementing checkpointing for long jobs  
❌ Using home directory for intensive I/O  
❌ Not cleaning up temporary files  
❌ Ignoring fair share usage impact  

✅ Queue jobs proactively  
✅ Right-size resource requests  
✅ Use time limits strategically  
✅ Use job arrays for parameter sweeps  
✅ Implement checkpointing and resumption  
✅ Use local storage for intensive I/O  
✅ Clean up temporary files  
✅ Monitor and manage fair share usage