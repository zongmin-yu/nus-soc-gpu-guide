#!/bin/bash
# GPU选择助手脚本

echo "🔍 GPU选择助手"
echo "=============="
echo ""

echo "📊 当前GPU可用情况:"
echo ""

# 显示详细的GPU信息
sinfo -p gpu -o "%20N %15G %10T %15C %10m %10e" --noheader | while read -r nodelist gres state cpus memory freemem; do
    if [[ "$gres" != "(null)" ]]; then
        # 解析GPU类型和数量
        gpu_info=$(echo "$gres" | sed 's/gpu://g')
        
        # 根据状态显示不同颜色(用符号代替)
        if [[ "$state" == "idle" ]]; then
            status_icon="✅"
        elif [[ "$state" == "mixed" ]]; then
            status_icon="🟡"
        else
            status_icon="❌"
        fi
        
        echo "$status_icon $nodelist"
        echo "    GPU: $gpu_info"
        echo "    状态: $state"
        echo "    CPU使用: $cpus"
        echo "    内存: ${memory}MB"
        echo ""
    fi
done

echo ""
echo "🎯 GPU选择建议:"
echo ""

# 获取当前队列情况
pending_nv=$(squeue -p gpu -h -o "%R" | grep -c "nv\|gres")
pending_a100=$(squeue -p gpu -h -o "%R" | grep -c "a100")
pending_h100=$(squeue -p gpu -h -o "%R" | grep -c "h100")

echo "📈 队列情况:"
echo "  普通GPU (nv): $pending_nv 个作业等待"
echo "  A100系列: $pending_a100 个作业等待" 
echo "  H100系列: $pending_h100 个作业等待"
echo ""

echo "💡 任务类型推荐:"
echo ""
echo "🚀 快速测试和开发:"
echo "   --gpus=nv:1          # 任意NVIDIA GPU (最快获得)"
echo "   --gpus=1             # 让系统自动分配"
echo ""
echo "⚡ 中等规模训练:"
echo "   --gpus=a100-40:1     # A100 40GB (性能好,等待时间适中)"
echo "   --gpus=nv:1 -C cuda75 # 指定CUDA 7.5+的GPU"
echo ""
echo "🔥 大规模训练/大模型:"
echo "   --gpus=a100-80:1     # A100 80GB (大内存)"
echo "   --gpus=h100-96:1     # H100 96GB (最强性能,可能需等待)"
echo ""

echo "📋 具体推荐:"

# 根据队列情况给出建议
if [ $pending_nv -lt 5 ]; then
    echo "  ✅ 推荐使用: --gpus=nv:1 (队列较短)"
elif [ $pending_a100 -lt 3 ]; then
    echo "  ✅ 推荐使用: --gpus=a100-40:1 (性能更好)"
else
    echo "  ⏳ 所有GPU队列较长，建议稍后再试"
fi

echo ""
echo "🔧 使用示例:"
echo "  sbatch --gpus=nv:1 my_job.sh          # 快速开始"
echo "  sbatch --gpus=a100-40:1 my_job.sh     # 平衡性能"
echo "  sbatch --gpus=h100-96:1 my_job.sh     # 最高性能"