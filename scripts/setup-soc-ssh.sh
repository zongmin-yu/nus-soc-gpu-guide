#!/bin/bash
# SoC服务器SSH设置助手脚本

echo "=== SoC服务器SSH设置助手 ==="

# 检查现有密钥
if [[ -f ~/.ssh/id_ed25519 ]]; then
    echo "✅ 已有SSH密钥: ~/.ssh/id_ed25519"
    echo "公钥内容:"
    cat ~/.ssh/id_ed25519.pub
else
    echo "⚠️  没有找到SSH密钥，正在生成..."
    ssh-keygen -t ed25519 -C "$(whoami)@$(hostname)" -f ~/.ssh/id_ed25519 -N ""
    echo "✅ 新SSH密钥已生成"
    cat ~/.ssh/id_ed25519.pub
fi

echo ""
echo "=== 设置步骤说明 ==="
echo "1. 复制上面的公钥内容"
echo "2. 登录到目标SoC服务器"
echo "3. 将公钥添加到目标服务器的 ~/.ssh/authorized_keys 文件"
echo ""

# 创建SSH配置模板
echo "=== 创建SSH配置模板 ==="

# 备份原配置
if [[ -f ~/.ssh/config ]]; then
    cp ~/.ssh/config ~/.ssh/config.backup.$(date +%Y%m%d_%H%M%S)
    echo "✅ 已备份原SSH配置"
fi

# 添加SoC服务器配置
cat >> ~/.ssh/config << 'EOF'

# SoC GPU服务器配置
Host xgpd1
    HostName xgpd1.comp.nus.edu.sg
    User zongminy
    IdentityFile ~/.ssh/id_ed25519
    ServerAliveInterval 60
    ServerAliveCountMax 3

Host xgpd2
    HostName xgpd2.comp.nus.edu.sg
    User zongminy
    IdentityFile ~/.ssh/id_ed25519
    ServerAliveInterval 60
    ServerAliveCountMax 3

Host xgpd3
    HostName xgpd3.comp.nus.edu.sg
    User zongminy
    IdentityFile ~/.ssh/id_ed25519
    ServerAliveInterval 60
    ServerAliveCountMax 3

Host xgpg1
    HostName xgpg1.comp.nus.edu.sg
    User zongminy
    IdentityFile ~/.ssh/id_ed25519
    ServerAliveInterval 60
    ServerAliveCountMax 3

Host xgpg2
    HostName xgpg2.comp.nus.edu.sg
    User zongminy
    IdentityFile ~/.ssh/id_ed25519
    ServerAliveInterval 60
    ServerAliveCountMax 3

# 如果需要访问其他SoC服务器，添加类似配置
# Host sunfire
#     HostName sunfire.comp.nus.edu.sg
#     User zongminy
#     IdentityFile ~/.ssh/id_ed25519
#     ServerAliveInterval 60
#     ServerAliveCountMax 3

EOF

echo "✅ SSH配置已更新"
echo ""
echo "=== 测试连接 ==="
echo "现在可以测试SSH连接:"
echo "ssh xgpd1 'hostname'"
echo "ssh xgpg1 'hostname'"
echo ""

# 创建快速复制公钥的脚本
cat > ~/workspace/scripts/copy-ssh-key.sh << 'EOF'
#!/bin/bash
# 快速复制SSH公钥到目标服务器

if [[ $# -ne 1 ]]; then
    echo "用法: $0 <目标服务器>"
    echo "示例: $0 xgpd1"
    echo "或者: $0 user@server"
    exit 1
fi

TARGET=$1

echo "正在复制SSH公钥到 $TARGET..."

# 使用ssh-copy-id (推荐)
if command -v ssh-copy-id >/dev/null; then
    ssh-copy-id -i ~/.ssh/id_ed25519.pub $TARGET
else
    # 手动方式
    echo "ssh-copy-id不可用，使用手动方式..."
    cat ~/.ssh/id_ed25519.pub | ssh $TARGET "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys && chmod 700 ~/.ssh"
fi

echo "测试连接..."
ssh $TARGET "echo '✅ SSH连接成功到 $(hostname)'"

EOF

chmod +x ~/workspace/scripts/copy-ssh-key.sh

echo "=== 快速设置命令 ==="
echo "复制公钥到目标服务器:"
echo "~/workspace/scripts/copy-ssh-key.sh xgpd1"
echo "~/workspace/scripts/copy-ssh-key.sh xgpg1"
echo ""
echo "测试连接:"
echo "ssh xgpd1 'pwd'"
echo "ssh xgpg1 'ls -la'"
echo ""

# 创建数据传输脚本模板
cat > ~/workspace/scripts/soc-data-transfer.sh << 'EOF'
#!/bin/bash
# SoC服务器间数据传输脚本

if [[ $# -ne 3 ]]; then
    echo "用法: $0 <源服务器:路径> <本地路径> <传输方向>"
    echo ""
    echo "传输方向:"
    echo "  download: 从远程服务器下载到本地"
    echo "  upload:   从本地上传到远程服务器"
    echo ""
    echo "示例:"
    echo "  $0 xgpd1:/home/z/zongminy/data.zip /tmp/data.zip download"
    echo "  $0 /tmp/results.tar xgpg1:/home/z/zongminy/results.tar upload"
    exit 1
fi

SOURCE=$1
DEST=$2
DIRECTION=$3

echo "=== SoC服务器数据传输 ==="
echo "方向: $DIRECTION"
echo "源: $SOURCE"
echo "目标: $DEST"
echo ""

case $DIRECTION in
    download)
        echo "正在下载..."
        scp -r $SOURCE $DEST
        ;;
    upload)
        echo "正在上传..."
        scp -r $SOURCE $DEST
        ;;
    *)
        echo "错误: 不支持的传输方向 $DIRECTION"
        exit 1
        ;;
esac

if [[ $? -eq 0 ]]; then
    echo "✅ 传输完成"
    ls -lh $DEST
else
    echo "❌ 传输失败"
    exit 1
fi

EOF

chmod +x ~/workspace/scripts/soc-data-transfer.sh

echo "=== 数据传输脚本 ==="
echo "使用脚本进行数据传输:"
echo "~/workspace/scripts/soc-data-transfer.sh xgpd1:/path/to/data.zip /tmp/data.zip download"
echo ""

echo "=== 下一步操作 ==="
echo "1. 如果需要访问其他服务器，运行:"
echo "   ~/workspace/scripts/copy-ssh-key.sh <目标服务器>"
echo ""
echo "2. 在job中使用SSH传输:"
echo "   scp other-server:/path/to/data /tmp/"
echo "   rsync -av other-server:/path/to/data/ /tmp/data/"
echo ""
echo "3. 测试连接:"
echo "   ssh xgpd1 'hostname && pwd'"

echo ""
echo "✅ SSH设置完成！"