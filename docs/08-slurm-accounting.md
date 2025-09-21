# Slurm Accounting

SoC Compute Cluster uses Slurm accounting to monitor and manage resource consumption. Accounting is used to track your usage of the cluster resources, and subsequently influences the scheduling priority of your submitted jobs. The heavier your resource consumption in more recent history will more negatively impact your job scheduling priority.

You may see terms like "billing" in the context of Slurm accounting. We do not actually bill you any monetary cost for your usage of the cluster. This billing is used to monitor usage and provides a basis for overall cluster management. You can use this information to optimise your resource consumption.

## Billing TRES

The compute cluster has resources such as CPU, memory, and other Generic Resources (GRES). An example of a GRES is a GPU. Some resources can be tracked — these are known as Trackable Resources (TRES). Apart from just simple monitoring, TRES can be used to enforce limits. TRES consumption can be billed, known as a Billing TRES, which is a special type of TRES.

The calculation of Billing TRES considers the amount of TRES allocated, with different weights applied to each type of TRES, and the amount of time that those resources were allocated.

## Current TRES Configuration

In SoC Compute Cluster, there are currently only two TRES configured: **CPU** and **GPU**. Resources are charged different rates depending on type and the Slurm partition in which they were requested. 

- **All CPU** is charged at **0.5 units** each
- **GPU charges** vary by type and partition:

| Partition | GPU: All others | GPU: A100-40 | GPU: H100-47 | GPU: H100-96 |
|-----------|----------------|--------------|--------------|--------------|
| gpu | 4.0 | 10.0 | 12.0 | 20.0 |
| gpu-long | 6.0 | 15.0 | 18.0 | 30.0 |

Like other TRES, Billing TRES can also be used to enforce limits. This does not apply to general users.

## Raw Usage and Fair Share Calculation

Your Billed TRES is summed into **Raw Usage** in the Slurm accounting database. You can find your Raw Usage by running `sshare`. Raw Usage "decays" over time; this will be explained later. Your Raw Usage, compared with other users, determines the **Effective Usage** of the cluster that is accrued to your account. This, in turn, determines your **Fair Share** value, which goes towards the computation of the priority of the next job you submit.

## Usage Decay

Your Raw Usage value will decay over time, and the configured **decay half-life is 10 days**. 

- The Billed TRES of a job just completed is added entirely to Raw Usage
- If you do not have any more jobs, your Raw Usage value will decrease gradually and become half its current value in 10 days
- This means that your more recent jobs' Billed TRES contributes more significantly to your Raw Usage than that of your older jobs

## Key Points

- **No monetary billing**: The term "billing" is used for resource tracking, not actual charges
- **Priority impact**: Higher recent usage leads to lower job priority
- **Time decay**: Usage impact decreases over time with a 10-day half-life
- **Fair sharing**: The system ensures equitable resource distribution among users

## Monitoring Your Usage

To check your current usage and fair share:
```bash
sshare
```

This command will show your Raw Usage and Fair Share values, helping you understand how your recent cluster usage affects your job priorities.