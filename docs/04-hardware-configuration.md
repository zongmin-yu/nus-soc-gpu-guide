# Compute Cluster Hardware Configuration

SoC Compute Cluster includes hardware with both x86-based (Intel and AMD) as well as ARM-based processors. There are also a variety of GPUs from both NVIDIA and AMD. The current inventory of hardware is listed in the table below.

**Note:** Due to hardware failures, the above list may not be completely accurate. Some nodes may no longer be present, or have lesser hardware (e.g. less RAM or fewer GPUs) than stated

## Node Naming Convention

- Nodes with **xcn*** in their names are conventional compute nodes.
- Nodes with **xgp*** in their names are compute nodes equipped with graphic cards (GPUs) for AI, Graphics and HPC.
- Nodes starting with **c*** in their names are hardware contributed from research grants for common use outside of reservation. Only the PI of the research grant has right of exclusive reservation for these nodes. (From 2023, all contributed nodes will be managed as part of the Slurm cluster.)

## Slurm Compute-Only Nodes

| Node | Qty | OS | CPU | RAM | Storage | Network | GPU | Year Added | Brand |
|------|-----|----|----|-----|---------|---------|-----|------------|-------|
| xcna0 - xcna15 | 16 | Ubuntu | 2 x E5-2620 v2 | 32GB DDR3 | 4TB SATA HDD | 1GbE | - | 2014 | Quanta |
| xcnb0 - xcnb19 | 20 | Ubuntu | 2 x Intel E5-2620 v2 | 64GB DDR3 | 4TB SATA HDD | 1GbE | - | 2015 | Quanta |
| xcnc0 - xcnc49 | 50 | Ubuntu | 2 x Intel E5-2620 v3 | 64GB DDR4 | 4TB SATA HDD | 1GbE | - | 2015 | Lenovo |
| xcnd0 - xcnd59 | 60 | Ubuntu | 2 x Intel E5-2620 v3 | 64GB DDR4 | 4TB SATA HDD | 1GbE | - | 2016 | Huawei |
| xcne0 - xcne7 | 8 | Ubuntu | 2 x Intel Xeon Gold 6230 (2.1GHz) | 768GB DDR4 | 960GB NVME & 1.92TB NVME | 10GbE | - | 2020 | Asus |
| xcnf0 - xcnf27 | 28 | Ubuntu | 1 x AMD EPYC 7763 | 1TB DDR4 | 3.84TB NVME | 10GbE | - | 2023 | Gigabyte |
| xcng0 - 1 | 2 | Ubuntu | 1 x Ampere Max M128-30 | 1TB DDR4 | 3.84TB NVME | 10GbE | - | 2023 | Gigabyte |

## Slurm Compute with GPU Nodes

| Node | Qty | OS | CPU | RAM | Storage | Network | GPU | Year Added | Brand |
|------|-----|----|----|-----|---------|---------|-----|------------|-------|
| xgpa0 - xgpa4 | 5 | Ubuntu | 2 x Intel E5-2620 v2 | 32GB DDR3 | 1TB SAS HDD | 1GbE | 2x K20m GPU | 2014 | SuperMicro |
| xgpb0 - xgpb2 | 3 | Ubuntu | 2 x Intel E5-2620 v4 | 64GB DDR4 | 1.2TB SSD | 10GbE | 1x NVIDIA Tesla P4 GPU | 2017 | SuperMicro |
| xgpc0 - xgpc9 | 10 | Ubuntu | 2 x Intel Xeon Silver 4108 | 128GB DDR4 | 960GB SSD & 6TB SATA HDD | 10GbE | 1x NVIDIA Tesla V100 GPU | 2018 | Asus |
| xgpd0 - xgpd9 | 10 | Ubuntu | 2 x Intel Xeon Silver 4108 | 128GB DDR4 | 960GB SSD & 6TB SATA HDD | 10GbE | 2x NVIDIA Titan V GPU | 2018 | Asus |
| xgpe0 - xgpe9 | 10 | Ubuntu | 2 x Intel Xeon Silver 4116 (2.1Ghz) | 256GB DDR4 | 960GB SSD & 3.84TB SSD | 10GbE | 1x NVIDIA Titan RTX GPU | 2019 | Asus |
| xgpe10 | 1 | Ubuntu | 2 x Intel Xeon Silver 4116 (2.1Ghz) | 256GB DDR4 | 960GB SSD & 3.84TB SSD | 10GbE | 2x NVIDIA Titan RTX GPU | 2019 | Asus |
| xgpe11 | 1 | Ubuntu | 2 x Intel Xeon Silver 4116 (2.1Ghz) | 512GB DDR4 | 960GB SSD & 3.84TB SSD | 10GbE | 2x NVIDIA Titan RTX GPU | 2019 | Asus |
| xgpf0 - xgpf9 | 10 | Ubuntu | 2 x Intel Xeon Silver 4116 (2.1Ghz) | 256GB DDR4 | 960GB SSD & 3.84TB SSD | 10GbE | 1x NVIDIA Tesla T4 GPU | 2019 | Asus |
| xgpf10 | 1 | Ubuntu | 2 x Intel Xeon Silver 4116 (2.1Ghz) | 256GB DDR4 | 960GB SSD & 3.84TB SSD | 10GbE | 2x NVIDIA Tesla T4 GPU | 2019 | Asus |
| xgpf11 | 1 | Ubuntu | 2 x Intel Xeon Silver 4116 (2.1Ghz) | 512GB DDR4 | 960GB SSD & 3.84TB SSD | 10GbE | 2x NVIDIA Tesla T4 GPU | 2019 | Asus |
| xgpg0-xgpg9 | 10 | Ubuntu | 2x AMD Epyc 7352 | 256GB | 960GB SSD & 3.8TB SSD | 10GbE | 1x NVIDIA A100 40GB | 2021 | Supermicro |
| amdgpu0-amdgpu3 | 4 | Ubuntu | 1x AMD EPYC 7642 | 512GB | 960GB SSD | 10GbE | 8x AMD MI50 | 2022 | Gigabyte |
| xgph0-xgph19 | 20 | Ubuntu | 2x Intel Xeon Gold 6326 | 256GB | 3.84TB SSD | 10GbE | 1x NVIDIA A100 80GB configured as 2x 40GB MIG devices | 2022 | Supermicro |
| xgpi0-xgpi24 | 25 | Ubuntu | 2x AMD Epyc 9334 | 1TB | 7.68TB SSD | 10GbE | 2x NVIDIA H100 96GB with 10 partitioned as 2x 47GB MIG devices and the rest native | 2024 | HPE |
| xgpj0 | 1 | Ubuntu | 1 x Ampere Altra | 128GB | 480GB SSD | 10GbE | 1x NVIDIA A100 80GB | 2024 | Gigabyte |
| xgpk0 | 1 | Ubuntu | - | - | - | 10GbE | - | 2025 | Supermicro |

## Slurm Login Nodes

| Node | Qty | OS | CPU | RAM | Storage | Network | GPU | Year Added | Brand |
|------|-----|----|----|-----|---------|---------|-----|------------|-------|
| xlogin0 -xlogin2 | 3 | Ubuntu | 2x AMD EPYC 7532 | 256GB | 2x 1.8TB SSD | 10GbE | - | 2022 | Gigabyte |

## Contributed Nodes from Research Grants (not managed by Slurm)

| Node | Qty | OS | CPU | RAM | Storage | Network | GPU | Year Added | Brand |
|------|-----|----|----|-----|---------|---------|-----|------------|-------|
| cgpa0 - cgpa3 | 4 | Ubuntu | 2x Intel Xeon Silver 4214 | 128GB | 960GB SSD & 8TB HDD | 1GbE | 4x NVIDIA RTX2080 | 2020 | Asus |
| cgpa4-10 | 7 | Ubuntu | 2x Intel Xeon Silver 4214R | 128GB | 960GB SSD & 8TB HDD | 1GbE | 4x NVIDIA A5000 | 2021 | Asus |
| cgpb0 | 1 | Ubuntu | 2x Intel Xeon Silver 4210 | 256GB | 3.2TB SSD | 10GbE | 2x NVIDIA Tesla V100 GPU | 2020 | HPE |