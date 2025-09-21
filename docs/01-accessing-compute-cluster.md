# Accessing the Compute Cluster

## Overview
All SoC users can use the Compute Cluster. You will need a SoC account. If you have not yet enabled your cluster access, you need to do so at My SoC Services.

Contributed hardware from research grants (see hardware configuration for list of nodes) continue to operate outside of Slurm. You can still SSH directly into these nodes as these are not managed by Slurm.

## Enabling and Disabling Cluster Access
Your Compute Cluster access is disabled by default. To use the cluster, you will need to enable it.

1. Go to My SoC Services.
2. Log in with your NUS-ID account.
3. Enable the SoC Compute Cluster service.

You can also disable your SoC Compute Cluster access at the above page. This is useful to prevent illegitimate access to your Compute Cluster account. The contents of your Compute Cluster home directory will be preserved as long as your SoC account remains active, and you can re-enable it at any time.

## Accessing Slurm Login Nodes
SoC Compute Cluster is managed by Slurm Workload Manager. You do not have direct SSH login access to compute nodes in the cluster. You must login to the designated login nodes (xlogin[12]) to submit and manage your jobs. Instead of selecting a specific login node, you can simply specify xlogin (or xlogin.comp.nus.edu.sg), which will direct you to one of xlogin[12] nodes.

### Connection Requirements
- SoC Compute Cluster Login Nodes are accessible within SoC. If you are outside of SoC, please connect via SoC VPN first.
- Use a SSH client with the following settings:
  - Hostname: xlogin.comp.nus.edu.sg
  - Username: Use your SoC Account
- If you are connecting for the first time, you will be asked if you want to continue. Answer yes.
- When prompted for password, use your SoC Account password.

It suffices to just use the hostname xlogin.comp.nus.edu.sg, which randomly selects any of the actual login nodes in the Compute Cluster. All login nodes are identical and you have access to the same cluster home directory in all of them, hence there is usually no need to choose specifically which one to use.

However, you can still choose specific login nodes if you need. E.g. if you are in xlogin1 and you wish to login to xlogin1, you may do so with the following command in your shell: ssh xlogin

**Important:** It is strongly recommended to use a simple SSH client. All major operating systems support SSH natively without needing 3rd party software. You should not run heavy-weight software like VS Code in the login nodes.

For information on using Slurm after login, please refer to the Slurm Quick Start Guide.

## Shell Prompt
The default compute node prompt follows the format:
```
<username>@<node>:<directory>$
```

Once you log in to your compute node, you will see a prompt similar to:
```
user1234@xlogin1:~$
```

This means you are logged on as user1234 into node xlogin1 and is currently in your home directory (denoted by ~).

## X11 Connections
Login nodes are configured to support SSH X11 tunneling. This provides a secure way to forward any GUI applications to your desktop. You just need to enable X11 support on your desktop to use this feature when you connect to the cluster.

Do note that even though the applications forwards the GUI to your desktop, the application is really running on the login node you are connected to. As such, it can only access the file system in the Compute Cluster and have no access to any files on your desktop.

See here for instructions to enable X11 tunneling on your ssh client.