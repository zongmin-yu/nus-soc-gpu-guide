# Getting Started with NUS SoC GPU Cluster

This folder contains practical guides and examples for getting started with the NUS SoC GPU cluster.

## Contents

### Basic Setup
- `01-environment-test.md` - Testing your environment and GPU access
- `02-first-gpu-job.md` - Running your first GPU job
- `03-framework-installation.md` - Installing PyTorch and other frameworks

### Job Examples
- `gpu-test-job.sh` - Basic GPU testing job script  
- `pytorch-test-job.sh` - PyTorch installation and testing
- `training-template.sh` - Template for ML training jobs

### Learning Resources  
- `common-commands.md` - Essential Slurm commands
- `gpu-selection-guide.md` - How to choose the right GPU
- `troubleshooting.md` - Common issues and solutions

## Quick Start
1. Run the environment test: `sbatch gpu-test-job.sh`
2. Install PyTorch: `sbatch pytorch-test-job.sh` 
3. Submit your first training job using the template

## Status Tracking
This directory will be updated as we progress through the setup and learning process.