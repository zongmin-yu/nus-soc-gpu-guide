# NUS SoC Compute Cluster Documentation

Welcome to the NUS School of Computing (SoC) GPU Compute Cluster documentation. This collection provides comprehensive information about accessing, using, and managing resources on the SoC compute cluster.

## Quick Start

1. **New to the cluster?** Start with [Accessing the Compute Cluster](01-accessing-compute-cluster.md)
2. **Want ML/DL training?** 🔥 **[YAML Conda Workflow](11-yaml-conda-workflow.md)** (Verified Pipeline!)
3. **Need quick commands?** Check the [Quick Reference](12-quick-reference.md)
4. **Ready to submit jobs?** See the [Slurm Quick Start Guide](05-slurm-quick-start.md)
5. **Need GPUs?** Read our [GPU Guide](03-gpu-guide.md)
6. **Coming from old system?** Use the [Migration Guide](10-migration-guide.md)

## Documentation Structure

### Essential Guides
- **[01-accessing-compute-cluster.md](01-accessing-compute-cluster.md)** - How to connect and login to the cluster
- **[02-storage.md](02-storage.md)** - Understanding cluster storage options and quotas
- **[05-slurm-quick-start.md](05-slurm-quick-start.md)** - Essential Slurm commands and job submission

### Hardware and Resources
- **[03-gpu-guide.md](03-gpu-guide.md)** - GPU types, selection, and allocation
- **[04-hardware-configuration.md](04-hardware-configuration.md)** - Detailed hardware inventory and specifications
- **[06-slurm-cluster-info.md](06-slurm-cluster-info.md)** - Slurm partitions, limits, and configuration

### Policies and Management
- **[07-policies-and-priority.md](07-policies-and-priority.md)** - Usage policies, job priority, and fair use guidelines
- **[08-slurm-accounting.md](08-slurm-accounting.md)** - Understanding resource billing and fair share

### Software and Migration
- **[09-software.md](09-software.md)** - Available software and installation guidelines
- **[10-migration-guide.md](10-migration-guide.md)** - Transitioning from legacy cluster to Slurm

### Verified Practical Guides ✅
- **[11-yaml-conda-workflow.md](11-yaml-conda-workflow.md)** - 🔥 **Complete YAML-driven ML workflow** (Tested & Verified)
- **[12-quick-reference.md](12-quick-reference.md)** - Command cheatsheet and templates
- **[13-troubleshooting.md](13-troubleshooting.md)** - Common issues and solutions

## Key Information

### Login Information
- **Hostname**: `xlogin.comp.nus.edu.sg`
- **Access**: Within SoC network or via SoC VPN
- **Authentication**: Use your SoC account credentials

### Important Limits
- **Max running jobs per user**: 16
- **Max submitted jobs per user**: 256
- **Home directory quota**: 500 GB
- **Scratch directory quota**: 500 GB

### Job Partitions
- **normal/gpu**: 3 hours max (15 min default)
- **long/gpu-long**: 3 days max (5 hours default)

### Popular GPU Types
- NVIDIA H100 (96GB/47GB)
- NVIDIA A100 (80GB/40GB)
- NVIDIA Tesla V100, Titan RTX, Tesla T4
- AMD MI50

## Getting Help

For technical support or questions about the cluster:
- Check the relevant documentation section first
- Contact SoC IT support for account or access issues
- Use `sinfo`, `squeue`, and other Slurm commands to check cluster status

## 🎯 Recommended Learning Path

**For Machine Learning/Deep Learning Users:**
1. [Quick Reference](12-quick-reference.md) - Get commands you need now
2. [YAML Conda Workflow](11-yaml-conda-workflow.md) - Complete verified pipeline  
3. [GPU Guide](03-gpu-guide.md) - Understanding GPU options
4. [Troubleshooting](13-troubleshooting.md) - When things go wrong

**For General HPC Users:**
1. [Accessing the Cluster](01-accessing-compute-cluster.md)
2. [Storage Guide](02-storage.md)
3. [Slurm Quick Start](05-slurm-quick-start.md)
4. [Policies and Priority](07-policies-and-priority.md)

## Important Reminders

1. **No direct SSH to compute nodes** - All jobs must go through Slurm
2. **Login nodes are for job management only** - Don't run heavy compute tasks
3. **Back up your data** - Cluster storage is not backed up
4. **Follow fair use policies** - Resources are shared among all SoC users
5. **Queue your jobs** - Don't wait for resources to be free before submitting

---

**Last Updated**: August 27, 2025  
**Status**: ✅ Verified with successful Job 80516 (A100-40GB, PyTorch 2.5.1)

*Last updated: Based on cluster documentation as of January 2025*