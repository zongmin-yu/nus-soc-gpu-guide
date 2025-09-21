# Moving from Legacy Compute Cluster to Slurm

SoC Compute Cluster is managed by Slurm Workload Manager since 2 Jan 2023. While in the past, users can login to any SoC Compute Node directly to run jobs interactively, all jobs must now be scheduled through Slurm.

This guide aims to help users coming from the old world legacy compute cluster environment to transition into the Slurm environment.

## Login Nodes

The first thing you must know if that you can only login to the designated login nodes. These are presently xlogin[012] (see hardware list). It is recommended that you use the canonical name `xlogin.comp.nus.edu.sg` instead of choosing a specific node. Unlike in the legacy compute cluster environment, users cannot login to the actual compute nodes.

Login nodes are meant only to be used for preparing, submitting, managing, and debugging jobs. Compute nodes are where actual compute jobs are scheduled and executed.

**Important:** Please do not use login nodes to execute heavy compute jobs or leave long-running processes.

## Compute Jobs

In the new Slurm environment, there is a change in how you execute jobs. Since you cannot login to the actual compute nodes to dispatch jobs interactively like you might have in the past, you need to use Slurm on login nodes to prepare and submit jobs.

Many jobs that you run before can likely run in Slurm with very minimal changes, along with some scheduling specifications in the submission command.

The most important thing to know, however, is that **your job must be able to run in batch mode**. You must understand that jobs are not launched interactively and directly by you. They are submitted to Slurm, which then schedules the jobs, along with those submitted by others, for execution at a later time on resources as they become available. While workarounds exist to provide some form of interactive access, they are simply inconvenient and largely impractical.

If what you are doing today is already a batch job, or can be converted into a batch job, then it is fairly trivial to let Slurm run your job. Otherwise, you must learn how to execute your job in batch mode. If you are not familiar with any scripting language, then you will have to learn that now.

Please read our Slurm Quick Start Guide to quickly familiarise yourself with various Slurm commands.

Any STDOUT produced by your job is collected by Slurm and saved in a log file that you can view when the job is completed. This log file will be `slurm-<jobid>.out` in the current working directory when you submit your job.

While your job executes, it has access to your home directory, as well as local (i.e. node-specific) temporary space; this is the same as in the legacy compute environment.

## Example Migration

Say you have an existing program that you run:

```bash
#!/bin/sh

computejob
```

You could simply give this to Slurm, though the proper way is to launch the actual program via the `srun` command. You'll see a reason why later. Thus, you should change your script as follows:

```bash
#!/bin/sh

srun computejob
```

Then submit this to Slurm by running: `sbatch job.sh` (assuming the above script is saved in the file job.sh)

The usefulness of using `srun` comes when you need to parallelise your job. If you submit the job as `sbatch -n 10 job.sh`, then 10 instances of `computejob` will be dispatched in parallel by the `srun` command. Note that Slurm doesn't spawn 10 instances of the script itself; only the command invoked via `srun` is parallelised. This allows the calling script to prepare data, consolidate results, or to process intermediate results to then subsequently call `srun` again to parallelise another heavy computational step.

To be clear, you do not need to use `srun` to run things that only need to run once. For example, a step that compiles a program to be used later, or a program that prepares data to be used by the entire job, can be executed directly in the batch script; it does not need to be parallelised by `srun`.

## Key Transition Points

### From Interactive to Batch Mode
- **Old way**: SSH directly to compute nodes and run commands interactively
- **New way**: Write shell scripts and submit them via `sbatch`

### Resource Allocation
- **Old way**: Choose any available node directly
- **New way**: Let Slurm scheduler allocate resources based on your requirements

### Job Monitoring
- **Old way**: Monitor jobs directly on the compute node
- **New way**: Use Slurm commands (`squeue`, `sacct`) and check log files

### Script Requirements
Not surprisingly, you should be familiar with shell scripting, or even reasonably proficient with it, in order to submit non-trivial batch jobs to Slurm. There are many resources on the Internet to learn about shell scripting. We have a few suggestions listed to learn more about Unix.

## Migration Timeline (Historical)

**Note (3 Jan 2023):** SoC Compute Cluster is now exclusively managed by Slurm Workload Manager. This page below is retained for archival and reference purposes.

### Background
Our SoC Compute Cluster is a shared resource provided primarily to support teaching in the school. All SoC users can use the cluster. We also permit use for research purposes on a shared basis, and presently allow exclusive node reservation for research projects (subject to our reservation policy). Our cluster ran without a workload manager or job scheduler for the last 9 years or so, although we did use Sun Grid Engine before that.

There has been high demand to use SoC Compute Cluster in recent years. For example, the GPU-equipped nodes are heavily oversubscribed and often experiences contention for exclusive reservation between multiple user groups. While we always prioritise teaching use, the exclusive reservation (including for both teaching and research) often results in compromises as well as leaving very few nodes available for general usage by our whole SoC community. This problem is exacerbated by the actual very low utilisation of the reserved nodes. A ballpark estimate puts 90% of reserved nodes are not running any useful jobs 90% of the time. This is because nodes are being reserved on an exclusive basis for long periods of time on the off-chance that they may be partially needed for a very small period of time.

Our current operating model is unable to cater to the very high demand despite having decent hardware and plentiful resources available.

### Why Slurm?
Slurm Workload Manager, or simply Slurm, is a scalable cluster management and job scheduling system for Linux compute clusters. Slurm can handle queuing of jobs submissions from users, arbitrate contention for resources (compute nodes, processors, GPUs), and schedule job execution on allocated resources. Slurm also provides a framework for starting, executing, and monitoring jobs.

By using Slurm, we can maximise utilisation of SoC Compute Cluster, because the compute nodes can be kept busy with running jobs continuously without idling away. We can also ensure more equitable fair-sharing of the compute resources.

We will still prioritise teaching use of the cluster because that is the cluster's primary purpose.