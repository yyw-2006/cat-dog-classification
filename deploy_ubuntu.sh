#!/bin/bash
# =================================================================
# 猫狗识别系统 - Ubuntu服务器自动部署脚本
# =================================================================

set -e  # 遇到错误立即退出

# 颜色输出函数
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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
PROJECT_NAME="cat-dog-recognition"
DEPLOY_DIR="/opt/catdog"
SERVICE_USER="catdog"
DOMAIN_NAME="${1:-localhost}"
PORT="${2:-5000}"

echo
echo "================================================================="
echo "          猫狗识别系统 Ubuntu 服务器部署工具"
echo "================================================================="
echo
echo "配置信息:"
echo "- 项目名称: $PROJECT_NAME"
echo "- 部署目录: $DEPLOY_DIR"
echo "- 服务用户: $SERVICE_USER"
echo "- 域名: $DOMAIN_NAME"
echo "- 端口: $PORT"
echo

# 检查是否为 root 用户
check_root() {
    if [[ $EUID -eq 0 ]]; then
        log_error "不建议使用 root 用户运行此脚本！"
        read -p "是否继续？(y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
}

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
    sudo apt update
    sudo apt upgrade -y
    log_info "系统更新完成"
}

# 安装基础依赖
install_dependencies() {
    log_step "安装基础依赖..."
    
    sudo apt install -y \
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
        software-properties-common \
        apt-transport-https \
        ca-certificates \
        gnupg \
        lsb-release
    
    # 安装Python包依赖（Ubuntu 24.04兼容版本）
    sudo apt install -y \
        libgl1-mesa-dev \
        libglib2.0-0t64 \
        libsm6 \
        libxext6 \
        libxrender-dev \
        libgomp1 \
        libfontconfig1-dev \
        libfreetype-dev || {
        log_warn "某些包安装失败，尝试替代包..."
        sudo apt install -y \
            mesa-utils \
            libglib2.0-0 \
            libfreetype6-dev || true
    }
    
    log_info "基础依赖安装完成"
}

# 创建服务用户
create_service_user() {
    log_step "创建服务用户..."
    
    if ! id "$SERVICE_USER" &>/dev/null; then
        sudo useradd -r -s /bin/bash -d $DEPLOY_DIR -m $SERVICE_USER
        log_info "用户 $SERVICE_USER 创建成功"
    else
        log_info "用户 $SERVICE_USER 已存在"
    fi
}

# 准备项目目录
prepare_project() {
    log_step "准备项目目录..."
    
    # 创建部署目录
    sudo mkdir -p $DEPLOY_DIR
    sudo chown $SERVICE_USER:$SERVICE_USER $DEPLOY_DIR
    
    # 复制项目文件（需要预先上传到服务器）
    CURRENT_DIR=$(pwd)
    if [[ -f "$CURRENT_DIR/run.py" ]]; then
        log_info "从当前目录复制项目文件..."
        sudo cp -r . $DEPLOY_DIR/
        sudo chown -R $SERVICE_USER:$SERVICE_USER $DEPLOY_DIR/
    else
        log_warn "未在当前目录找到项目文件，请确保项目文件已上传到服务器"
        log_info "请将项目文件上传到 $DEPLOY_DIR 目录"
        return 1
    fi
    
    # 创建必要目录
    sudo -u $SERVICE_USER mkdir -p $DEPLOY_DIR/{uploads/images,processed/images,logs,instance}
    
    log_info "项目目录准备完成"
}

# 设置Python环境
setup_python_environment() {
    log_step "设置Python环境..."
    
    cd $DEPLOY_DIR
    
    # 创建虚拟环境
    sudo -u $SERVICE_USER python3 -m venv venv
    
    # 激活虚拟环境并安装依赖
    sudo -u $SERVICE_USER bash -c "
        source venv/bin/activate
        pip install --upgrade pip
        pip install -r requirements.txt
    "
    
    log_info "Python环境设置完成"
}

# 初始化数据库
initialize_database() {
    log_step "初始化数据库..."
    
    cd $DEPLOY_DIR
    
    if [[ -f "init_db.py" ]]; then
        sudo -u $SERVICE_USER bash -c "
            source venv/bin/activate
            python init_db.py
        "
        log_info "数据库初始化完成"
    else
        log_warn "未找到 init_db.py，跳过数据库初始化"
    fi
}

# 配置防火墙
configure_firewall() {
    log_step "配置防火墙..."
    
    # 检查ufw是否安装
    if command -v ufw >/dev/null 2>&1; then
        sudo ufw allow ssh
        sudo ufw allow $PORT/tcp
        sudo ufw --force enable
        log_info "防火墙配置完成"
    else
        log_warn "UFW防火墙未安装，请手动配置防火墙规则"
    fi
}

# 创建systemd服务
create_systemd_service() {
    log_step "创建systemd服务..."
    
    sudo tee /etc/systemd/system/catdog.service > /dev/null <<EOF
[Unit]
Description=Cat Dog Recognition Service
After=network.target

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_USER
WorkingDirectory=$DEPLOY_DIR
Environment=PATH=$DEPLOY_DIR/venv/bin
ExecStart=$DEPLOY_DIR/venv/bin/python run.py --host 0.0.0.0 --port $PORT
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
    
    # 重新加载systemd并启用服务
    sudo systemctl daemon-reload
    sudo systemctl enable catdog.service
    
    log_info "systemd服务创建完成"
}

# 配置Nginx反向代理（可选）
setup_nginx() {
    log_step "配置Nginx反向代理..."
    
    read -p "是否安装并配置Nginx反向代理？(y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # 安装Nginx
        sudo apt install -y nginx
        
        # 创建Nginx配置
        sudo tee /etc/nginx/sites-available/catdog > /dev/null <<EOF
server {
    listen 80;
    server_name $DOMAIN_NAME;

    # 客户端最大上传文件大小
    client_max_body_size 20M;

    # 静态文件处理
    location /static/ {
        alias $DEPLOY_DIR/app/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # 代理到Flask应用
    location / {
        proxy_pass http://127.0.0.1:$PORT;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 300;
        proxy_connect_timeout 300;
        proxy_send_timeout 300;
    }
}
EOF
        
        # 启用站点
        sudo ln -sf /etc/nginx/sites-available/catdog /etc/nginx/sites-enabled/
        sudo rm -f /etc/nginx/sites-enabled/default
        
        # 测试配置并重启Nginx
        sudo nginx -t
        sudo systemctl restart nginx
        sudo systemctl enable nginx
        
        log_info "Nginx配置完成"
    else
        log_info "跳过Nginx配置"
    fi
}

# 启动服务
start_services() {
    log_step "启动服务..."
    
    # 启动猫狗识别服务
    sudo systemctl start catdog.service
    
    # 检查服务状态
    if sudo systemctl is-active --quiet catdog.service; then
        log_info "猫狗识别服务启动成功"
    else
        log_error "猫狗识别服务启动失败"
        sudo systemctl status catdog.service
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
    echo "  HTTP:  http://$DOMAIN_NAME:$PORT"
    if command -v nginx >/dev/null 2>&1; then
        echo "  Nginx: http://$DOMAIN_NAME"
    fi
    echo ""
    echo "管理命令:"
    echo "  查看状态: sudo systemctl status catdog.service"
    echo "  查看日志: sudo journalctl -u catdog.service -f"
    echo "  重启服务: sudo systemctl restart catdog.service"
    echo "  停止服务: sudo systemctl stop catdog.service"
    echo ""
    echo "文件位置:"
    echo "  项目目录: $DEPLOY_DIR"
    echo "  日志文件: $DEPLOY_DIR/logs/"
    echo "  配置文件: $DEPLOY_DIR/.env"
    echo ""
    echo "⚠️  重要提醒:"
    echo "1. 请修改 $DEPLOY_DIR/.env 文件中的配置"
    echo "2. 确保已上传训练好的模型文件到 $DEPLOY_DIR/models/ 目录"
    echo "3. 定期备份数据库和上传的文件"
    echo "=================================="
}

# 主函数
main() {
    log_info "开始部署猫狗识别系统..."
    
    check_root
    check_os
    update_system
    install_dependencies
    create_service_user
    prepare_project
    setup_python_environment
    initialize_database
    configure_firewall
    create_systemd_service
    setup_nginx
    start_services
    health_check
    show_deployment_info
    
    log_info "部署完成！🎉"
}

# 执行主函数
main "$@"