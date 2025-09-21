# Storage

SoC Compute Cluster provides several storage spaces for your use. These are:

## Cluster Home Directory
This is your home directory in SoC Compute Cluster. This is a network file system that uses all-flash storage. Each user has 500 GB of quota.

The Cluster Home Directory is the home directory in SoC Compute Cluster, and which is accessible on every cluster node. Note that this Cluster Home Directory is not the same as your SoC account home directory (i.e. in the stf* or stu* servers).

You can use the Cluster Home Directory as your main persistent storage for all your work in SoC Compute Cluster. It is a fast Network File System (NFS) that uses all-flash storage with 100 GbE network connections.

**Important Notes:**
- Although your cluster home directory is on redundant, distributed storage, it is not backed up. You are advised to perform your own backups where necessary.
- The Cluster Home Directory being on NFS may not be best suited for active compute jobs especially if they are dependent on heavy storage I/O. You should consider using local flash storage (/tmp) on individual nodes if your jobs require heavy storage I/O.

## Cluster Scratch Directory
This is additional storage you can use if you need to store more files than your main Cluster Home Directory can accommodate. This is also a network file system, but uses slower conventional hard disks for storage. Your Cluster Scratch Directory is located under /mnt/scratch. Each user has 500 GB of quota.

## Local Temporary Storage
This is /tmp on each cluster node. It is a local flash storage. Its contents are local to each cluster node. It is the fastest storage, and it best suited for active compute jobs that are dependent on storage I/O.

### Important Notes About Local Storage:
- This storage is transient
- On compute nodes, this storage is lost immediately when the job ends
- On login nodes, this storage is cleared at regular intervals
- Files written into this directory are only available on that specific node

## Disk Storage Details

Nodes in the SoC Compute Cluster have two types of storage spaces available to users: home directory space and local temporary storage.

### Network Shared Storage
Network shared storage is convenient to use since they are accessible from multiple locations. This type of storage, however, is generally slow (relative to local storage) as it is bottlenecked by the network.

### Local Temporary Storage Performance
All nodes have local temporary storage located at /tmp. Local temporary storage is faster than network storage. Most of the newer cluster nodes use NVMe storage which support very high read/write I/O. If your compute job requires very high performance storage I/O, you should use this local temporary storage instead of your home directory.