# Compute Cluster Software

SoC Compute Cluster run Linux. All nodes, apart from contributed nodes (cgp*) are installed with **Ubuntu 24.04 LTS**. Contributed nodes (cgp*) may run other versions of Ubuntu/Linux, but they are not part of the Slurm scheduling engine anyway so they are likely not a concern to most people.

You can find the exact kernel version on a node by running `uname -a`.

## Software Generally Available on All Nodes

There are many standard software installed in all SoC Compute Cluster nodes. The list below provides a non-exhaustive list. Version numbers are not listed because they are ever-changing. In some cases, multiple versions of the same software may be installed.

- **Compilers and build tools** such as: gcc, g++, make, autoconf, pkgconf
- **Script interpreters and their libraries** such as: python3, perl
- **Debuggers, testing, and profiling tools**: gdb, valgrind, stress
- **Version control**: git, subversion
- **OpenJDK**
- **OpenMPI**
- **Many other libraries, utilities**

**Important:** We do not accept requests for software version upgrades beyond what is available from the standard repositories. This is in order to preserve software uniformity and standardization across the cluster.

## Software on GPU nodes

- **cuda**
- **libcudnn9**

Presently, **CUDA 12.5 and 12.9** are installed on GPU nodes and login nodes.

For Tensorflow, using a virtual environment is the recommended install method. Please refer to the following link to install Tensorflow in your own virtual environment: https://www.tensorflow.org/install/install_linux#InstallingVirtualenv

## Additional Software Options

If you need a software that is not installed in the cluster, you have two options:

### 1. Self-serve installation
Install the software package yourself in your home directory, including building from source if required. Please see the section below for more information.

### 2. Request installation as part of standard cluster software
We will consider this option if the software is of general interest to many cluster users, and if the software is available from an established and well-supported package repository.

We will consider, on a case-by-case basis, special circumstances such as software that requires special licensing.

## Self-Serve Installation

You often don't need the sysadmin or root privileges to install software. As a Linux-based system, you can install many software in your home directory on your own. In fact, many software are designed to accommodate such installation scenarios. This gives you the flexibility to customise your software environment to your needs.

Software that need to be compiled from source will often support alternate installation directories, along with options to use libraries and headers from alternate locations. For example, if you didn't like the version of gcc provided in the cluster, you can build and install a version of your choosing in your home directory.

### PyTorch Installation Example

Here is an example with installing PyTorch, using instructions from https://pytorch.org/get-started/locally/. This is an extremely simple one-line command:

```bash
pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

A simple test of PyTorch:

```python
import torch
x = torch.rand(5, 3)
print(x)
torch.cuda.is_available()
```

That should return an output like:

```
tensor([[0.8223, 0.4933, 0.9050],
        [0.1506, 0.7412, 0.3561],
        [0.5156, 0.7406, 0.2933],
        [0.5583, 0.0318, 0.8593],
        [0.8585, 0.0251, 0.0586]])
True
```

### Conda Installation

You can install Conda by following instructions from https://conda.io/projects/conda/en/latest/user-guide/install/linux.html.

Most python software and modules are very conveniently packaged for ease of installation by anyone with very little experience. This includes Python environments such as Jupyter Notebook. This is also the case other scripting languages like Perl (which has a CPAN library).

## Software Problems?

We run a forward-looking cluster and strive to provide you with bleeding edge software. In the course of deploying kernel updates, some software applications might cease to work. If you encounter such behavior, you can help resolve the issue by notifying us immediately with detailed information describing what happened, how it happened, where it happened and why (maybe you know better than us!) it occurred.

## Restrictions

### No Docker
We do not entertain requests for running docker images or other container equivalents due to security reasons. Docker images are typically just a convenient bundling of several software packages; there is no reason why you cannot install the actual software directly.

### No 'root'
We do not entertain requests for delegation of 'root' privilege or 'sudo'. For the purposes of software installation, you can usually install needed software into your home directory.

Many users are under the mistaken impression that only "root" can install software. This is often because the default install location is a common system-owned directory. It is almost always trivial to install the software somewhere else. If you absolutely require "root" to install or run the software, it is likely that there is some security issue that will prevent us from supporting such requests.