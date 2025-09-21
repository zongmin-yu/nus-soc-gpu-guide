#!/bin/bash
# GPU等待时间预测脚本

echo "⏰ GPU等待时间估算器"
echo "===================="
echo ""

echo "📊 实时队列分析:"
echo ""

# 分析各类GPU的队列情况
analyze_gpu_queue() {
    local gpu_pattern=$1
    local gpu_name=$2
    
    # 统计该类GPU的总数和使用情况
    total_nodes=$(sinfo -p gpu -h -o "%N %G %T" | grep "$gpu_pattern" | wc -l)
    idle_nodes=$(sinfo -p gpu -h -o "%N %G %T" | grep "$gpu_pattern" | grep -c "idle")
    mixed_nodes=$(sinfo -p gpu -h -o "%N %G %T" | grep "$gpu_pattern" | grep -c "mixed")
    allocated_nodes=$(sinfo -p gpu -h -o "%N %G %T" | grep "$gpu_pattern" | grep -c "alloc")
    
    # 统计等待该类GPU的作业数
    pending_jobs=$(squeue -p gpu -h -o "%R" | grep -i "$gpu_pattern" | wc -l)
    
    # 计算可用资源
    available_resources=$((idle_nodes + mixed_nodes))
    
    # 估算等待时间
    if [ $pending_jobs -eq 0 ] && [ $available_resources -gt 0 ]; then
        wait_time="立即可用 ⚡"
        wait_minutes=0
    elif [ $pending_jobs -le $available_resources ]; then
        wait_time="1-5分钟 🟢"
        wait_minutes=3
    elif [ $pending_jobs -le $((available_resources * 2)) ]; then
        wait_time="5-15分钟 🟡"
        wait_minutes=10
    elif [ $pending_jobs -le $((available_resources * 5)) ]; then
        wait_time="15-60分钟 🟠"
        wait_minutes=30
    else
        wait_time="1小时+ 🔴"
        wait_minutes=90
    fi
    
    echo "🎮 $gpu_name:"
    echo "   总节点: $total_nodes"
    echo "   空闲: $idle_nodes | 部分使用: $mixed_nodes | 已分配: $allocated_nodes"
    echo "   等待作业: $pending_jobs"
    echo "   预计等待: $wait_time"
    echo ""
}

# 分析不同GPU类型
analyze_gpu_queue "nv:1" "普通GPU (V100/TITAN V/T4)"
analyze_gpu_queue "a100-40" "A100-40GB" 
analyze_gpu_queue "a100-80" "A100-80GB"
analyze_gpu_queue "h100-47" "H100-47GB"
analyze_gpu_queue "h100-96" "H100-96GB"

echo "🕐 队列时间影响因素:"
echo ""

# 检查当前时间
current_hour=$(date +%H)
current_day=$(date +%u)  # 1=Monday, 7=Sunday

echo "📅 时间因素:"
if [ $current_hour -ge 9 ] && [ $current_hour -le 17 ] && [ $current_day -le 5 ]; then
    echo "   ⚠️  工作时间 (9-17点, 周一到周五): 队列较长"
    time_multiplier=1.5
elif [ $current_hour -ge 18 ] && [ $current_hour -le 23 ]; then
    echo "   🟡 晚上时间 (18-23点): 队列适中"
    time_multiplier=1.0
else
    echo "   ✅ 非高峰时间: 队列较短"
    time_multiplier=0.7
fi

echo ""
echo "👥 用户活跃度:"
active_users=$(squeue -h | cut -d' ' -f4 | sort | uniq | wc -l)
total_jobs=$(squeue -h | wc -l)
echo "   活跃用户: $active_users"
echo "   总作业数: $total_jobs"

if [ $total_jobs -lt 20 ]; then
    echo "   🟢 集群负载较低"
elif [ $total_jobs -lt 50 ]; then
    echo "   🟡 集群负载适中"
else
    echo "   🔴 集群负载较高"
fi

echo ""
echo "💡 优化建议:"
echo ""

# 给出具体建议
if [ $total_jobs -lt 20 ]; then
    echo "✅ 现在是提交作业的好时机!"
    echo "   推荐: 可以提交到任何GPU类型"
    echo "   预计等待: 0-5分钟"
else
    echo "⚠️  集群较繁忙，建议:"
    echo "   1. 优先选择 --gpus=nv:1 (通用GPU)"
    echo "   2. 避免 --gpus=h100-96:1 (高端GPU竞争激烈)"
    echo "   3. 考虑非高峰时间提交"
fi

echo ""
echo "⏱️  历史等待时间统计 (基于经验):"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "GPU类型          工作时间    非高峰时间   深夜"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "V100/TITAN V     2-10分钟   立即-2分钟   立即"
echo "A100-40GB        5-20分钟   2-5分钟     立即-2分钟"
echo "A100-80GB        10-30分钟  5-10分钟    2-5分钟"
echo "H100-47GB        15-45分钟  10-20分钟   5-10分钟"
echo "H100-96GB        30分钟-2小时 20-60分钟 10-30分钟"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo ""
echo "🚀 快速提交策略:"
echo "   sbatch --gpus=1 job.sh              # 让系统选择最快的"
echo "   sbatch --gpus=nv:1 job.sh           # 指定普通GPU"  
echo "   sbatch --time=00:15:00 job.sh       # 短时间作业优先级高"

echo ""
echo "📈 实时监控:"
echo "   watch -n 10 'squeue -u \$USER'     # 监控你的作业"
echo "   watch -n 30 'sinfo -p gpu'        # 监控GPU可用性"