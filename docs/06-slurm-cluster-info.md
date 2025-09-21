# Slurm Cluster Information

This page provides information about the Slurm configuration in SoC Compute Cluster. With a few exceptions, all cluster nodes are now managed by Slurm. You must use Slurm to submit jobs.

## Slurm Cluster Nodes

The Slurm nodes currently comprises:

- **Login nodes**: xlogin[1-2]
- **Compute nodes**: xcn*, xgp*

Login nodes are for interactive access, job submission, job monitoring, and other interaction with Slurm. Please do not use login nodes to run heavy compute jobs. The compute nodes are where jobs submitted to Slurm are executed. For details on the hardware configuration of these compute nodes, please refer to: hardware.

## Partitions

There are two partitions (aka queues) to cater to different kind of job runtimes.

| Partition Names | Max / Default Time | Priority Value | "Nice" Bonus |
|----------------|-------------------|----------------|--------------|
| normal, gpu | 3 hr / 15 mins | 800 | +200 for jobs 15 mins or less |
| long, gpu-long | 3 days / 5 hours | 200 | +400 for jobs 5 hrs or less; +200 for jobs 1 day or less |

The "nice" values are added for shorter jobs within their respective partitions to provide the effect of a bonus priority. For example, a 15 mins (default) job in the normal partition will effectively receive a partition priority of 1000 (800 + 200); a 1 day job in the long partition will effectively receive a partition priority of 400 (200 + 200).

### Partition Distribution

We use the following guiding principle in distributing compute nodes across the partitions:

- Normal and gpu partitions have the 1st 80% of each compute hardware type
- Long and gpu-long partitions have the last 80% of each compute hardware type

The partitions overlap, and a node may be in more than one partition. The actual distribution may be adjusted to suit load requirements. Additional partitions may be created for special uses (e.g. to support a SoC course). To find out which nodes are available in a partition, run: `sinfo`.

Our goal is to ensure that both short jobs and long jobs can be adequately served. Shorter jobs will receive higher priority, but both normal/long partitions each have dedicated compute nodes to run their own jobs.

## Hardware and GPU Selection

There are several options for selecting the types of hardware, including GPUs, you require. Please refer to our hardware inventory for the list of all hardware in the cluster.

Specific compute hardware families can be selected by specifying them as features to Slurm. This is done via the `-C` argument. For example, to use the xcng* nodes, you can specify `-C xcng` to salloc or sbatch.

For GPU hardware information and instructions on how to request GPU resources, please refer to: gpu

## Other Limits

At present, each user is permitted to have a maximum of **16 running jobs** (MAXJOBS), and **256 jobs submitted** (MAXSUBMIT). We will adjust this figure based on our findings during the pilot trial to determine what makes good fair-sharing sense in our environment.

You can also find the current MAXJOBS and MAXSUBMIT by checking against your user in `sacctmgr list associations`.

## Login and Job Submission

You need to login to the Slurm login nodes listed above to submit jobs, monitor jobs, and run other Slurm client commands. You can also use these nodes to write your submit scripts, prepare your job, and debug your job. Please do not use the login nodes for heavy compute work.

**Important:** All jobs on the compute nodes must be submitted through Slurm. You cannot directly login to any of the Slurm compute nodes.