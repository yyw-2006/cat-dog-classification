#!/bin/bash
# =================================================================
# 猫狗识别系统 - Ubuntu Root用户部署脚本
# =================================================================

set -e

# 颜色输出函数
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# 配置变量
DEPLOY_DIR="/opt/catdog"
PORT="5000"

echo
echo "================================================================="
echo "          猫狗识别系统 Ubuntu Root用户部署工具"
echo "================================================================="
echo
echo "配置信息:"
echo "- 部署目录: $DEPLOY_DIR"
echo "- 运行用户: root"
echo "- 端口: $PORT"
echo

# 检查是否为root用户
if [[ $EUID -ne 0 ]]; then
    log_error "此脚本需要root权限，请使用sudo或切换到root用户"
    exit 1
fi

# 检查操作系统
check_os() {
    log_step "检查操作系统..."
    
    if [[ -f /etc/os-release ]]; then
        . /etc/os-release
        OS=$NAME
        VERSION=$VERSION_ID
        log_info "检测到操作系统: $OS $VERSION"
    else
        log_error "无法检测操作系统版本"
        exit 1
    fi
}

# 更新系统
update_system() {
    log_step "更新系统包..."
    apt update
    apt upgrade -y
    log_info "系统更新完成"
}

# 安装基础依赖
install_dependencies() {
    log_step "安装基础依赖..."
    
    apt install -y \
        python3 \
        python3-pip \
        python3-venv \
        python3-dev \
        build-essential \
        curl \
        wget \
        git \
        vim \
        htop \
        unzip \
        net-tools
    
    # 安装Python包依赖（Ubuntu 24.04兼容版本）
    apt install -y \
        libgl1-mesa-dev \
        libglib2.0-0t64 \
        libsm6 \
        libxext6 \
        libxrender-dev \
        libgomp1 \
        libfontconfig1-dev \
        libfreetype-dev || {
        log_warn "某些包安装失败，尝试替代包..."
        apt install -y \
            mesa-utils \
            libglib2.0-0 \
            libfreetype6-dev || true
    }
    
    log_info "基础依赖安装完成"
}

# 准备项目目录
prepare_project() {
    log_step "准备项目目录..."
    
    # 创建部署目录
    mkdir -p $DEPLOY_DIR
    
    # 复制项目文件
    CURRENT_DIR=$(pwd)
    if [[ -f "$CURRENT_DIR/run.py" ]]; then
        log_info "从当前目录复制项目文件..."
        cp -r . $DEPLOY_DIR/
        # 清理不需要的文件
        rm -rf $DEPLOY_DIR/.git || true
        rm -rf $DEPLOY_DIR/__pycache__ || true
        rm -rf $DEPLOY_DIR/cat_dog_env || true
    else
        log_warn "未在当前目录找到项目文件，请确保项目文件已上传到服务器"
        exit 1
    fi
    
    # 创建必要目录
    mkdir -p $DEPLOY_DIR/{uploads/images,processed/images,logs,instance}
    
    log_info "项目目录准备完成"
}

# 设置Python环境
setup_python_environment() {
    log_step "设置Python环境..."
    
    cd $DEPLOY_DIR
    
    # 创建虚拟环境
    python3 -m venv venv
    
    # 激活虚拟环境并安装依赖
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    
    log_info "Python环境设置完成"
}

# 初始化数据库
initialize_database() {
    log_step "初始化数据库..."
    
    cd $DEPLOY_DIR
    
    if [[ -f "init_db.py" ]]; then
        source venv/bin/activate
        python init_db.py
        log_info "数据库初始化完成"
    else
        log_warn "未找到 init_db.py，跳过数据库初始化"
    fi
}

# 创建systemd服务
create_systemd_service() {
    log_step "创建systemd服务..."
    
    tee /etc/systemd/system/catdog.service > /dev/null <<EOF
[Unit]
Description=Cat Dog Recognition Service
After=network.target

[Service]
Type=simple
User=root
Group=root
WorkingDirectory=$DEPLOY_DIR
Environment=PATH=$DEPLOY_DIR/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
Environment=PYTHONPATH=$DEPLOY_DIR
ExecStartPre=/bin/bash -c 'source $DEPLOY_DIR/venv/bin/activate'
ExecStart=$DEPLOY_DIR/venv/bin/python $DEPLOY_DIR/run.py --host 0.0.0.0 --port $PORT
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
    
    # 重新加载systemd并启用服务
    systemctl daemon-reload
    systemctl enable catdog.service
    
    log_info "systemd服务创建完成"
}

# 配置防火墙
configure_firewall() {
    log_step "配置防火墙..."
    
    # 检查ufw是否安装
    if command -v ufw >/dev/null 2>&1; then
        ufw allow ssh
        ufw allow $PORT/tcp
        ufw --force enable
        log_info "防火墙配置完成"
    else
        log_warn "UFW防火墙未安装，请手动配置防火墙规则"
    fi
}

# 启动服务
start_services() {
    log_step "启动服务..."
    
    # 启动猫狗识别服务
    systemctl start catdog.service
    
    # 检查服务状态
    if systemctl is-active --quiet catdog.service; then
        log_info "猫狗识别服务启动成功"
    else
        log_error "猫狗识别服务启动失败"
        systemctl status catdog.service
        return 1
    fi
}

# 健康检查
health_check() {
    log_step "执行健康检查..."
    
    # 等待服务启动
    sleep 10
    
    # 检查端口是否监听
    if netstat -tlnp | grep ":$PORT " >/dev/null; then
        log_info "✅ 端口 $PORT 正在监听"
    else
        log_error "❌ 端口 $PORT 未在监听"
        return 1
    fi
    
    # 检查HTTP响应
    if curl -f http://localhost:$PORT >/dev/null 2>&1; then
        log_info "✅ HTTP服务响应正常"
    else
        log_warn "⚠️  HTTP服务可能需要时间启动"
    fi
}

# 显示部署信息
show_deployment_info() {
    log_step "部署完成！"
    
    echo "=================================="
    echo "🎉 猫狗识别系统部署成功！"
    echo "=================================="
    echo "访问地址:"
    echo "  HTTP:  http://$(hostname -I | awk '{print $1}'):$PORT"
    echo "  本地:  http://localhost:$PORT"
    echo ""
    echo "管理命令:"
    echo "  查看状态: systemctl status catdog.service"
    echo "  查看日志: journalctl -u catdog.service -f"
    echo "  重启服务: systemctl restart catdog.service"
    echo "  停止服务: systemctl stop catdog.service"
    echo ""
    echo "文件位置:"
    echo "  项目目录: $DEPLOY_DIR"
    echo "  日志文件: $DEPLOY_DIR/logs/"
    echo "  配置文件: $DEPLOY_DIR/.env"
    echo ""
    echo "⚠️  重要提醒:"
    echo "1. 服务以root用户运行，请注意安全"
    echo "2. 请修改 $DEPLOY_DIR/.env 文件中的配置"
    echo "3. 确保已上传训练好的模型文件到 $DEPLOY_DIR/models/ 目录"
    echo "=================================="
}

# 主函数
main() {
    log_info "开始部署猫狗识别系统（Root用户模式）..."
    
    check_os
    update_system
    install_dependencies
    prepare_project
    setup_python_environment
    initialize_database
    create_systemd_service
    configure_firewall
    start_services
    health_check
    show_deployment_info
    
    log_info "部署完成！🎉"
}

# 执行主函数
main "$@"