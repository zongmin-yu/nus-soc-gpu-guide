# Slurm Quick Start Guide

This guide provides some quick information to help you get started using Slurm in SoC Compute Cluster. Please refer to the official Slurm documentation for more comprehensive information.

**Prerequisites:** You have to login to the Slurm login nodes (xlogin0, xlogin1, or xlogin2) to run these commands.

For users familiar with the legacy compute cluster environment, the Moving from Legacy Compute Cluster to Slurm guide may help with your transition.

## General Cluster Commands

- **sinfo**: Show status of nodes and partitions in the Slurm cluster.
- **squeue**: Show the Slurm job queue.

## Submitting Batch Jobs

Batch submission is the primary and preferred method of submitting jobs to Slurm. In batch submission, you have to write a batch script to run your job. This can include multiple commands in multiple steps, and you have full flexibility in determining how the job will be executed. The script is submitted to Slurm for queuing, and you can logoff immediately. Slurm will schedule the job automatically.

**Note:** Slurm batch jobs are simply Unix shell scripts. There is no new scripting language to learn. You must have at least some basic familiarity with writing shell scripts to get something useful done with Slurm.

### Basic Commands

**sbatch**: Submit batch script to Slurm.

### Simple Batch Script Example

```bash
#!/bin/sh

srun sleep 60
```

Name the script sleep.sh. Then submit the job with this command: 
```bash
sbatch sleep.sh
```

If you want to run 10 instances of this sleep 60, then submit the job as: 
```bash
sbatch -n 10 sleep.sh
```

When your batch job completes, Slurm writes its terminal output to the `slurm-<jobid>.out` file.

### Advanced Batch Script Example

There are many arguments that you can give to sbatch to specify different job requirements, such as requirement for processors, distinct nodes, need for GPU, etc. Some of these arguments can also be specified inside the batch script like in the following:

```bash
#!/bin/sh
#SBATCH --time=12
#SBATCH --job-name=mytestjob
#SBATCH --mail-type=BEGIN,END,FAIL
#SBATCH --mail-user=user@comp.nus.edu.sg

srun someprogram
```

The above specified a time limit of 12 minutes, a job name, and that email be sent on the specified job events.

### GPU Job Example

You can ask for a GPU allocation by adding the `-G 1` argument to sbatch. For example:

```bash
#!/bin/sh
#SBATCH --job-name=gpujob
#SBATCH --gpus=1

srun somegpuprogram
```

The above asks for one GPU from a node in the standard partition. You may also request allocation of specific GPU types with something like `--gpus=a100:1`. Currently, specific types like a100, t4, and titan may be specified. The list of GPU types can be found at the Slurm Info page; you can also refer to our hardware inventory.

### Complex Job Workflow Example

You can also develop your script to perform some job preparation functions before your main compute job runs, or perform some cleanup or results collection after the job runs. Here's an example:

```bash
#!/bin/sh

# Do some job preparation. E.g. copy data to /tmp.
TMPDIR=`mktemp -d`
cp ~/jobdata/* $TMPDIR

# Do the job and tell it where to find the working directory.
srun someprogram $TMPDIR

# Copy out the results and cleanup.
cp $TMPDIR/* ~/jobresults/
rm -rf $TMPDIR
```

You might want to do this if you want your compute job to read/write data to the respective compute node's local storage. Please remember to copy out files from the local storage you need, because otherwise you may not easily get back access to the specific compute node to get the files. Leftover files in local storage will be removed from time to time.

## Run Adhoc Jobs

You can also run jobs on an adhoc basis. Note that such jobs require you to release the allocation when you are done, otherwise they will run until timeout. Please note that any idle time is accrued against your fairshare usage and thus deprioritises your subsequent job allocations.

These commands require you to wait for an allocation to succeed before you can continue to issue any commands. If the resources you require are not available, you'll have to wait. This is unlike the sbatch command which returns immediately and automatically executes your job in accordance to the Slurm scheduler algorithm.

### salloc

**salloc**: Obtain a job allocation, execute commands, then release the allocation. This allows you to pseudo-interactively run a job once an allocation is available.

### srun

**srun**: Within a job allocation, dispatch commands in parallel. When run outside a job allocation, this command can automatically obtain an allocation.

### Examples

Here's an example:

```bash
user@xlogin0:~$ salloc
salloc: Granted job allocation 7731
user@xlogin0:~$ srun hostname
xcnb0
user@xlogin0:~$ exit
salloc: Relinquishing job allocation 7731
user@xlogin0:~$
```

**Important:** Always remember to exit your salloc subshell to release your resource allocation, otherwise you will continue to hold the allocation until the predefined time limit, and accrue against your fairshare usage.

You can also directly use srun to obtain a job allocation to run a command directly:

```bash
user@xlogin0:~$ srun -N 2 hostname
xgpc0
xgpc1
user@xlogin0:~$
```

In the above, the specified argument means to allocate two tasks on distinct compute nodes. The difference between running salloc and invoking srun directly outside of an salloc allocation is that the former allows you to run multiple commands (i.e. steps) within the same allocation (i.e. the resources will not change), while the latter allocates and releases the allocation with each command invocation.

You can give the `-p` parameter to both salloc and srun to specify the partition to get your allocation from.

Both these methods of running jobs are not ideal, because you must wait for an allocation before the job will run.

## Job Management and Monitoring

- **squeue**: Check the Slurm job queue. You can see jobs of other users in the queue as well.
- **scancel <jobid>**: Cancel a specified job (jobid can be found when job is queued, or from the squeue command). If the job is running, it will be aborted.
- **sacct**: List job accounting information. You can find jobs that are already over, including its status and exit code. This command can provide a lot of job and accounting information; please consult the man pages for more details.
- **sprio**: List factors that comprises jobs' scheduling priority.

Slurm batch jobs output a *.log file. This contains the stdout of your batch script. If you need to check the "progress" of your batch script, you can check the output of this file. Ideally, you should setup your batch job to write informative output to a log file so that you can see how the job is progressing.

## Interactive Shell

Although we generally say that you cannot get an interactive shell access into a compute node, there is actually a way to request one through Slurm. This may be useful to help debug problems that happen only while running under Slurm. Please note that any idle time is accrued against your fairshare usage and thus deprioritises your subsequent job allocations. Users who keep idle job allocations may also be penalised in their subsequent job allocation priority.

```bash
user@xlogin1:~$ salloc
salloc: Granted job allocation 7763
user@xlogin1:~$ srun --pty bash
user@xcnb0:~$ hostname
xcnb0
user@xcnb0:~$ exit
exit
user@xlogin1:~$ exit
exit
salloc: Relinquishing job allocation 7763
user@xlogin1:~$
```

**Important:** Please do not hog resources by needlessly hanging on to them through such shell accesses. Time spent still counts towards your fairshare usage, i.e. you may be disadvantaged in future scheduling due to the amount of resources you've consumed.

## Selecting Nodes for Job

By default, Slurm will consider all cluster nodes for the scheduling of your job. Since the cluster comprises many different hardware types with varying configurations, this may sometimes be undesirable. For example, you may require to use a specific type of GPU like the NVIDIA Titan V. In this case, you can specify the type of GPU required by using the `-G` parameter.

```bash
$ salloc -G titanv
```

The list of valid GPU types can be found in slurm-info.

You can choose the exact compute node to run your job on if, for some reason, you absolutely require that very specific node. You should not do this under most circumstances, since it is most disadvantageous to you when it comes to scheduling priority. Specific nodes can be selected by using the `-w` parameter with salloc or sbatch.

```bash
$ salloc -w xcna99
```

Given that the cluster is a shared environment, you should setup your jobs to not have dependency on any specific nodes. It is best that you select nodes by other criterion.

**Note:** Your job will only be considered for scheduling when the required node is available.

## Job Priority

The priority of jobs currently in queue is listed by the sprio command. Several factors go into determining a job's priority. The two most important factors are "fairshare", and a combination of "partition" and "nice". (Note: The nice value is shown only with the %N output format field.)

Please refer to job-priority for more information.