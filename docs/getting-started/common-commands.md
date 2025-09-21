# Essential Slurm Commands Reference

## Job Submission

### Basic GPU Job:
```bash
sbatch --gpus=1 my_script.sh
```

### Specific GPU Type:
```bash
sbatch --gpus=a100-40:1 script.sh    # A100 40GB
sbatch --gpus=h100-96:1 script.sh    # H100 96GB (premium)
sbatch --gpus=nv:1 script.sh         # Any NVIDIA GPU
```

### Resource Specifications:
```bash
sbatch --gpus=1 --cpus-per-task=8 --mem=32G --time=02:00:00 script.sh
```

### Interactive Session:
```bash
salloc --gpus=1 --time=01:00:00
srun --pty bash
```

## Job Monitoring

### Check Your Jobs:
```bash
squeue -u $USER                    # Your jobs only
squeue -u $USER --states=PD        # Pending jobs
squeue -u $USER --states=R         # Running jobs
```

### Job Details:
```bash
scontrol show job JOBID            # Detailed job info
sacct -j JOBID                     # Job accounting info
```

### Cancel Jobs:
```bash
scancel JOBID                      # Cancel specific job
scancel -u $USER                   # Cancel all your jobs
scancel -u $USER --state=PD        # Cancel pending jobs
```

## Cluster Status

### Node Information:
```bash
sinfo                              # All partitions
sinfo -p gpu                       # GPU partition only
sinfo -N -l                        # Detailed node list
```

### GPU Availability:
```bash
sinfo -o "%N %G %T %C"             # Nodes with GPU info
sinfo -p gpu --format="%N %G %t %C %m"
```

### Queue Status:
```bash
squeue                             # All jobs in queue
squeue --start                     # Show estimated start times
sprio -u $USER                     # Your job priorities
```

## Resource Usage

### Your Usage Statistics:
```bash
sshare -u $USER                    # Fair share info
sacct -u $USER --starttime=today   # Today's job history
```

### Job Resource Usage:
```bash
sacct -j JOBID --format=JobID,JobName,MaxRSS,Elapsed,CPUTime
```

## File Management

### Storage Usage:
```bash
du -sh ~                           # Home directory usage
du -sh ~/workspace/                # Workspace usage
df -h /tmp                         # Temp storage (when on compute node)
```

### Output Files:
```bash
tail -f slurm-JOBID.out            # Monitor job output
less slurm-JOBID.err               # Check error messages  
```

## Environment Management

### Activate ML Environment:
```bash
source ~/venvs/ml-env/bin/activate
# Or use convenience script:
source ~/activate-ml-env.sh
```

### Check Environment:
```bash
which python                       # Python location
pip list | grep torch              # PyTorch version
python -c "import torch; print(torch.cuda.is_available())"
```

## Useful Aliases
Add to your `~/.bashrc`:
```bash
alias sq='squeue -u $USER'
alias sqi='sinfo -p gpu'
alias activate-ml='source ~/activate-ml-env.sh'
alias gpu-test='sbatch ~/workspace/jobs/gpu-test-job.sh'
```

## Job Script Templates

### Basic GPU Job:
```bash
#!/bin/bash
#SBATCH --job-name=my-job
#SBATCH --partition=gpu
#SBATCH --gpus=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=%j.out
#SBATCH --error=%j.err

source ~/venvs/ml-env/bin/activate
python my_script.py
```

### Multi-GPU Job:
```bash
#!/bin/bash
#SBATCH --job-name=multi-gpu
#SBATCH --gpus=2
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=2
#SBATCH --time=04:00:00

source ~/venvs/ml-env/bin/activate
python -m torch.distributed.launch --nproc_per_node=2 train.py
```

### Array Job:
```bash
#!/bin/bash
#SBATCH --job-name=param-sweep
#SBATCH --gpus=1
#SBATCH --array=1-10
#SBATCH --time=02:00:00

source ~/venvs/ml-env/bin/activate
python train.py --lr=0.$SLURM_ARRAY_TASK_ID
```

## Emergency Commands

### Kill All Your Jobs:
```bash
scancel -u $USER
```

### Check Cluster Issues:
```bash
sinfo -R                           # Node reservations/issues
squeue --start                     # Job start time estimates
```

### Get Help:
```bash
man sbatch                         # Detailed command help
scontrol show config | grep MaxTime # Time limits
sacctmgr list associations user=$USER # Your limits
```

## Performance Monitoring

### During Job Execution:
```bash
# On compute node (via srun):
nvidia-smi                         # GPU utilization
htop                              # CPU/memory usage
watch -n 1 nvidia-smi             # Continuous monitoring
```

### Post-Job Analysis:
```bash
sacct -j JOBID --format=JobID,MaxRSS,MaxVMSize,CPUTime,Elapsed,ExitCode
```