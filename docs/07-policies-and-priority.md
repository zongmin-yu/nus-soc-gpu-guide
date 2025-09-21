# Policies and Priority

## Compute Cluster Policy

The SoC Compute Cluster is available to all SoC users for teaching, self-learning, and research purposes. These policies have been developed to provide guidance on the administration and usage of the compute cluster.

### Purpose

The SoC Compute Cluster serves multiple purposes. We expect the primary objectives and priorities on desired usage intent will evolve.

**At present:** The primary purpose of the SoC Compute Cluster is to serve the teaching needs of SoC courses. This includes activities relating to lessons, hands-on lab, assignments, and projects. After this primary objective is met, the compute cluster resources may also be used for individual self-learning and other SoC research projects.

**Future:** We plan to embark on expanding the compute cluster resources to accommodate specific capacity that is prioritised or even dedicated to serve SoC researchers. We will update this purpose statement in due course.

### Prohibited Activities

Activities such as cryptocurrency mining, password cracking, code breaking, and other illicit endeavours are prohibited. Users may not use the compute cluster for any purpose that is in violation of Singapore's Compute Misuse Act.

The following activities are not allowed:

- You may not run empty jobs, jobs that don't do useful work, or jobs that pretend to do useful work. While we don't disallow running dummy jobs for testing purposes, such tests should be brief (max 1 minute), and not repeated more than absolutely necessary.
- You may not run your own instance of SSHD or implement any other mechanism that provides you with remote access into the cluster apart from the system provided SSH login. This includes reverse tunnelling that allows the cluster to access or be accessed by resources anywhere else other than your own client computer that is used to access the cluster.
- You may not provide anyone else any kind of access or use of the cluster, whether it be directly or indirectly through a middleware service or other frontend service.
- Your use of the cluster must be for yourself. You may not run jobs on behalf of anyone else.

Furthermore, please take note of the following prohibitions:

- **Account sharing** of any kind is prohibited. You may not use other users' accounts, and you may not allow others to use your accounts. You may not run jobs on behalf of others.
- You may not create any kind of service that federates SoC Compute Cluster as part of some other service.

## Fair Usage on Compute Nodes

Compute nodes are for running actual compute jobs. All jobs must be scheduled through Slurm.

In general, use of compute nodes in an interactive manner is prohibited. An exception is allowed for limited interactive use in order to test or debug jobs, including for purposes specifically required to complete a lab assignment required by a SoC course, under the following conditions:

- Interactive use is the only feasible option.
- There must be no exclusive node usage, or any consumption of so much resources that results in exclusive node usage.
- The session is used only for as long as the resources are actually required.
- A reasonable idle time of 30 minutes is allowed, beyond which the job allocation must be released.
- Running of empty jobs to create the illusion of an active session is prohibited.

Jobs in violation of this fair usage policy may be cancelled without notice.

You are advised not to run interactive development environments directly on the compute nodes. Jobs that run environments such as VS Code and Jupyter will be considered as interactive usage and subject to the above conditions.

Additionally, jobs that are found to do no useful work, or that pretend to do useful work, for over 30 minutes may be terminated.

Users who are found to be repeatedly violating this fair usage policy on compute nodes will have their access suspended.

## Fair Usage on Login Nodes

The login nodes are meant to be used only for submitting and managing Slurm jobs, including ancillary activities such as preparing your jobs, testing, debugging, job output consolidation, and data transfers.

In general, please do not run compute jobs or leave long-running processes in these nodes.

Login nodes are meant to be used interactively, which means that you are actually connected to use the nodes interactively. Since they are shared computing resources, please do not leave sessions running for excessive periods of time. This includes the use of session management programs like screen and tmux, as well as interactive development environments such as VS Code and Jupyter. As far as practicable, batch your jobs instead of running them interactively.

**Login node limits:**
- ulimit enforcement of: 5 min CPU time, 80 processes, 4 GB RSS.
- Processes with an elapsed time of 12 hours or more may be terminated.

## Job Priority

SoC Compute Cluster priorities job scheduling using Slurm's priority/multifactor plugin. Not all of Slurm's priority factors are used, and not all priority factors are applicable to all users or use-cases.

Jobs submitted in the usual 'normal' and 'long' partitions make use of the following factors:

| Factor | Description | Weight |
|--------|-------------|--------|
| Fair-share | Inverse of the proportion of resources that has been consumed by the user. See below for more details. | 200000 |
| Job Age | Age of the job in queue, normalised against the longest waiting job. | 1000 |
| Job Size | Inverse of the number of CPUs requested, normalised against the least number of CPUs requested. | 1000 |
| Partition | Value fixed in accordance to partition requested. Refer to partition priority values listed in slurm-info. | (as is) |
| Nice | Value fixed in accordance to partition requested. Refer to partition priority values listed in slurm-info. Users can further "nice" their jobs (to lower the priority). | (as is) |

The partition factor above is stated unweighted (i.e. "as is") because the values provided in the slurm-info page has already been computed with weight. The "Nice" factor is used to add bonus to the priority value for shorter jobs, again as described in the slurm-info page.

## Job Queue

SoC Compute Cluster is configured with 4 standard partitions. These are synonymous with queues. There are two partitions for short jobs, and two partitions for long jobs, and between them, one partition is for non-GPU jobs while the other is for GPU jobs. Please refer to slurm-info for more information. You do not need to choose the partitions, as one will be selected for you based on your job characteristics.

With a cluster that is managed by Slurm, you are supposed to submit jobs for queueing. You should not expect jobs to always run immediately. Many users watch the Slurm job queue and submit a job only when resources are available. Their thinking is to only submit a job if it can run immediately. If a job ends up waiting in a queue, they may cancel the job, and resubmit again at another time when resources are available. This completely runs against the whole concept of a job queue and you will most certainly disadvantage yourself.

## Queueing Tips

You should always submit your job, and let it remain on the queue even if it cannot run immediately. Of course, it is fine to cancel a job if you don't need it after all, or want to change some job parameters. Leaving your job on the queue ensures that:

1. You will get your turn sooner than if you did not stay on the queue. If you leave the queue, you lose your queue position, and if all other factors are equal, others who submit a newer job will end up ahead of you.

2. Jobs staying on queue gives us important statistical basis to determine demand for our cluster resources and to make decisions on upgrades and expansions. If no one queues jobs when they cannot run immediately, it will mean that our available resources are sufficient to meet all the resource demands, and thus will not provide us evidence of need to upgrade or expand.

**Real-life analogy:** Let's say there's a popular food stall that has a long queue. If you wait on the sidelines to wait until there is no queue or the queue is short, others who simply join the queue will get their turn much earlier than you. If everyone stays on the sidelines and not want to queue, then it would look like the stall isn't all that popular.

Note that there are a few users who have smartly queued their jobs so that the small number of them actually consume a significant portion of the cluster resources. Please do learn to queue and batch your jobs for submission.

### Other tips:

- Avoid choosing a specific compute node. It is possible that your job can run if the Slurm scheduler is allowed to assign other available nodes.
- Avoid choosing a specific GPU type if your job actually can run on other types.

## System Maintenance and Reboots

Under normal circumstances, login nodes will be rebooted during off-hours without notice. Compute nodes will be drained by Slurm scheduler before reboots. However, any cluster node, including the entire cluster, may be rebooted at any time for any emergency updates, patching, or other urgent maintenance.

You are advised to always have checkpoints in your job so that any interrupted work can be recovered without substantial loss of time, effort, or resources.