#!/bin/bash

# =================================================================
# 猫狗识别系统 - 云服务器自动部署脚本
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
DOMAIN_NAME="${DOMAIN_NAME:-your-domain.com}"
EMAIL="${EMAIL:-admin@your-domain.com}"
APP_USER="${APP_USER:-catdog}"

# 检查是否为 root 用户
check_root() {
    if [[ $EUID -eq 0 ]]; then
        log_error "不要使用 root 用户运行此脚本！"
        exit 1
    fi
}

# 检查操作系统
check_os() {
    log_step "检查操作系统..."
    
    if [[ -f /etc/redhat-release ]]; then
        OS="centos"
        PKG_MANAGER="yum"
    elif [[ -f /etc/debian_version ]]; then
        OS="ubuntu"
        PKG_MANAGER="apt"
    else
        log_error "不支持的操作系统！仅支持 CentOS/RHEL 和 Ubuntu/Debian"
        exit 1
    fi
    
    log_info "检测到操作系统: $OS"
}

# 安装基础依赖
install_dependencies() {
    log_step "安装基础依赖..."
    
    if [[ $OS == "ubuntu" ]]; then
        sudo apt update
        sudo apt install -y curl wget git vim htop unzip
    elif [[ $OS == "centos" ]]; then
        sudo yum update -y
        sudo yum install -y curl wget git vim htop unzip
    fi
    
    log_info "基础依赖安装完成"
}

# 安装 Docker
install_docker() {
    log_step "安装 Docker..."
    
    if command -v docker &> /dev/null; then
        log_info "Docker 已安装，跳过"
        return
    fi
    
    # 安装 Docker
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    rm get-docker.sh
    
    # 将用户添加到 docker 组
    sudo usermod -aG docker $USER
    
    # 启动 Docker 服务
    sudo systemctl enable docker
    sudo systemctl start docker
    
    log_info "Docker 安装完成"
}

# 安装 Docker Compose
install_docker_compose() {
    log_step "安装 Docker Compose..."
    
    if command -v docker-compose &> /dev/null; then
        log_info "Docker Compose 已安装，跳过"
        return
    fi
    
    # 下载最新版本的 Docker Compose
    COMPOSE_VERSION=$(curl -s https://api.github.com/repos/docker/compose/releases/latest | grep 'tag_name' | cut -d\" -f4)
    sudo curl -L "https://github.com/docker/compose/releases/download/${COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    
    log_info "Docker Compose 安装完成"
}

# 配置防火墙
configure_firewall() {
    log_step "配置防火墙..."
    
    if [[ $OS == "ubuntu" ]]; then
        # UFW 配置
        sudo ufw --force enable
        sudo ufw allow ssh
        sudo ufw allow 80/tcp
        sudo ufw allow 443/tcp
        sudo ufw reload
    elif [[ $OS == "centos" ]]; then
        # Firewalld 配置
        sudo systemctl enable firewalld
        sudo systemctl start firewalld
        sudo firewall-cmd --permanent --add-service=ssh
        sudo firewall-cmd --permanent --add-service=http
        sudo firewall-cmd --permanent --add-service=https
        sudo firewall-cmd --reload
    fi
    
    log_info "防火墙配置完成"
}

# 部署应用
deploy_application() {
    log_step "部署应用..."
    
    # 创建项目目录
    PROJECT_DIR="/home/$USER/$PROJECT_NAME"
    if [[ -d $PROJECT_DIR ]]; then
        log_warn "项目目录已存在，正在备份..."
        sudo mv $PROJECT_DIR ${PROJECT_DIR}.backup.$(date +%Y%m%d_%H%M%S)
    fi
    
    # 克隆或复制项目代码（这里假设代码已经上传到服务器）
    mkdir -p $PROJECT_DIR
    
    # 如果是从 Git 仓库部署
    # git clone https://github.com/yourusername/cat-dog-recognition.git $PROJECT_DIR
    
    cd $PROJECT_DIR
    
    # 复制生产环境配置
    cp .env.production .env
    
    # 修改配置文件中的域名
    sed -i "s/your-domain.com/$DOMAIN_NAME/g" .env
    sed -i "s/your-domain.com/$DOMAIN_NAME/g" docker/nginx.production.conf
    
    # 创建必要的目录
    mkdir -p uploads/images processed/images models logs/nginx docker/ssl
    
    # 设置正确的权限
    chmod -R 755 uploads processed logs
    
    log_info "应用部署完成"
}

# 获取 SSL 证书
setup_ssl() {
    log_step "配置 SSL 证书..."
    
    # 安装 Certbot
    if [[ $OS == "ubuntu" ]]; then
        sudo apt install -y certbot
    elif [[ $OS == "centos" ]]; then
        sudo yum install -y certbot
    fi
    
    # 生成 SSL 证书
    sudo certbot certonly --standalone \
        --email $EMAIL \
        --agree-tos \
        --no-eff-email \
        -d $DOMAIN_NAME \
        -d www.$DOMAIN_NAME
    
    # 复制证书到项目目录
    sudo cp /etc/letsencrypt/live/$DOMAIN_NAME/fullchain.pem docker/ssl/cert.pem
    sudo cp /etc/letsencrypt/live/$DOMAIN_NAME/privkey.pem docker/ssl/key.pem
    
    # 设置证书权限
    sudo chown $USER:$USER docker/ssl/*
    chmod 600 docker/ssl/*
    
    # 设置自动续期
    (crontab -l 2>/dev/null; echo "0 12 * * * /usr/bin/certbot renew --quiet && docker-compose restart nginx") | crontab -
    
    log_info "SSL 证书配置完成"
}

# 启动服务
start_services() {
    log_step "启动服务..."
    
    cd $PROJECT_DIR
    
    # 构建并启动服务
    docker-compose -f docker-compose.production.yml build
    docker-compose -f docker-compose.production.yml up -d
    
    # 等待服务启动
    log_info "等待服务启动..."
    sleep 30
    
    # 检查服务状态
    docker-compose -f docker-compose.production.yml ps
    
    log_info "服务启动完成"
}

# 健康检查
health_check() {
    log_step "执行健康检查..."
    
    # 检查服务是否正常运行
    if curl -f http://localhost/health &> /dev/null; then
        log_info "✅ 应用服务运行正常"
    else
        log_error "❌ 应用服务异常"
        return 1
    fi
    
    # 检查 HTTPS
    if curl -f https://$DOMAIN_NAME/health &> /dev/null; then
        log_info "✅ HTTPS 服务运行正常"
    else
        log_warn "⚠️  HTTPS 服务可能存在问题"
    fi
}

# 显示部署信息
show_deployment_info() {
    log_step "部署完成！"
    
    echo "=================================="
    echo "🎉 猫狗识别系统部署成功！"
    echo "=================================="
    echo "访问地址:"
    echo "  HTTP:  http://$DOMAIN_NAME"
    echo "  HTTPS: https://$DOMAIN_NAME"
    echo ""
    echo "管理命令:"
    echo "  查看日志: cd $PROJECT_DIR && docker-compose -f docker-compose.production.yml logs -f"
    echo "  重启服务: cd $PROJECT_DIR && docker-compose -f docker-compose.production.yml restart"
    echo "  停止服务: cd $PROJECT_DIR && docker-compose -f docker-compose.production.yml down"
    echo ""
    echo "⚠️  重要提醒:"
    echo "1. 请修改 .env 文件中的 SECRET_KEY"
    echo "2. 确保已上传训练好的模型文件到 models/ 目录"
    echo "3. 定期备份数据库和上传的文件"
    echo "=================================="
}

# 主函数
main() {
    log_info "开始部署猫狗识别系统..."
    
    # 参数检查
    if [[ -z $DOMAIN_NAME ]] || [[ $DOMAIN_NAME == "your-domain.com" ]]; then
        log_error "请设置正确的域名！"
        echo "使用方法: DOMAIN_NAME=yourdomain.com ./deploy.sh"
        exit 1
    fi
    
    check_root
    check_os
    install_dependencies
    install_docker
    install_docker_compose
    configure_firewall
    deploy_application
    setup_ssl
    start_services
    health_check
    show_deployment_info
    
    log_info "部署完成！🎉"
}

# 执行主函数
main "$@"