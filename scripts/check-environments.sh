#!/bin/bash
# 环境查看脚本 - 让你了解所有Python环境的位置和状态

echo "🐍 Python环境全览"
echo "===================="
echo ""

echo "📍 系统Python:"
echo "  位置: $(which python3)"
echo "  版本: $(python3 --version)"
echo "  可用包: $(python3 -m pip list 2>/dev/null | wc -l) 个"
echo ""

echo "📁 虚拟环境 (venv):"
if [ -d ~/venvs/ ]; then
    echo "  根目录: ~/venvs/"
    for env in ~/venvs/*/; do
        if [ -d "$env" ]; then
            env_name=$(basename "$env")
            size=$(du -sh "$env" | cut -f1)
            echo "    ✅ $env_name - 大小: $size"
            if [ -f "$env/pyvenv.cfg" ]; then
                python_ver=$(grep "version" "$env/pyvenv.cfg" | cut -d'=' -f2 | tr -d ' ')
                echo "       Python版本: $python_ver"
            fi
        fi
    done
else
    echo "  ❌ 没有找到venv环境"
fi
echo ""

echo "🐍 Conda环境:"
if [ -d ~/miniconda3/ ] || [ -d ~/anaconda3/ ]; then
    if [ -d ~/miniconda3/ ]; then
        conda_root=~/miniconda3/
        echo "  根目录: ~/miniconda3/"
    else
        conda_root=~/anaconda3/
        echo "  根目录: ~/anaconda3/"
    fi
    
    size=$(du -sh "$conda_root" | cut -f1)
    echo "  总大小: $size"
    
    if [ -d "$conda_root/envs/" ]; then
        echo "  环境列表:"
        for env in "$conda_root"/envs/*/; do
            if [ -d "$env" ]; then
                env_name=$(basename "$env")
                env_size=$(du -sh "$env" | cut -f1)
                echo "    ✅ $env_name - 大小: $env_size"
            fi
        done
    else
        echo "  📦 只有base环境"
    fi
else
    echo "  ❌ Conda未安装"
fi
echo ""

echo "💾 存储使用情况:"
echo "  Home目录总使用: $(du -sh ~ | cut -f1) / 500GB"
if [ -d ~/venvs/ ]; then
    echo "  Venv环境占用: $(du -sh ~/venvs/ | cut -f1)"
fi
if [ -d ~/miniconda3/ ]; then
    echo "  Conda占用: $(du -sh ~/miniconda3/ | cut -f1)"
fi
echo ""

echo "🔍 当前激活的环境:"
if [ -n "$VIRTUAL_ENV" ]; then
    echo "  ✅ Venv: $(basename $VIRTUAL_ENV)"
elif [ -n "$CONDA_DEFAULT_ENV" ]; then
    echo "  ✅ Conda: $CONDA_DEFAULT_ENV"
else
    echo "  ⚪ 使用系统Python"
fi
echo ""

echo "⚡ 快速激活命令:"
if [ -d ~/venvs/ml-env/ ]; then
    echo "  PyTorch (venv): source ~/venvs/ml-env/bin/activate"
    echo "  或使用便捷脚本: source ~/activate-ml-env.sh"
fi
if [ -d ~/miniconda3/ ]; then
    echo "  Conda: source ~/miniconda3/bin/activate && conda activate ml-env"
    echo "  或使用便捷脚本: source ~/activate-conda-ml.sh"
fi
echo ""

echo "📊 环境对比:"
echo "┌─────────────┬──────────────┬─────────────┬──────────────┐"
echo "│ 环境类型    │ 安装位置     │ 管理方式    │ 状态         │"
echo "├─────────────┼──────────────┼─────────────┼──────────────┤"
echo "│ 系统Python  │ /usr/bin/    │ 系统管理    │ ✅ 可用      │"
if [ -d ~/venvs/ml-env/ ]; then
echo "│ PyTorch     │ ~/venvs/     │ venv        │ ✅ 已安装    │"
else
echo "│ PyTorch     │ ~/venvs/     │ venv        │ ❌ 未安装    │"
fi
if [ -d ~/miniconda3/ ]; then
echo "│ Conda       │ ~/miniconda3/│ conda       │ ✅ 已安装    │"
else
echo "│ Conda       │ ~/miniconda3/│ conda       │ ❌ 未安装    │"
fi
echo "└─────────────┴──────────────┴─────────────┴──────────────┘"