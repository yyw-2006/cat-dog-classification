#!/bin/bash
# =================================================================
# 猫狗识别系统 - Ubuntu服务器文件传输脚本
# =================================================================

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 配置变量
SERVER_IP="${1}"
USERNAME="${2:-ubuntu}"
REMOTE_DIR="/tmp/cat-dog-project"

if [[ -z "$SERVER_IP" ]]; then
    echo "使用方法: $0 <服务器IP> [用户名]"
    echo "示例: $0 192.168.1.100 ubuntu"
    exit 1
fi

echo "================================================================="
echo "        猫狗识别系统 Ubuntu 服务器文件传输工具"
echo "================================================================="
echo "目标服务器: $USERNAME@$SERVER_IP"
echo "远程目录: $REMOTE_DIR"
echo

# 检查必要文件
check_files() {
    log_info "检查必要文件..."
    
    local missing_files=()
    
    [[ ! -f "run.py" ]] && missing_files+=("run.py")
    [[ ! -f "requirements.txt" ]] && missing_files+=("requirements.txt")
    [[ ! -d "app" ]] && missing_files+=("app/")
    [[ ! -d "ml" ]] && missing_files+=("ml/")
    [[ ! -d "config" ]] && missing_files+=("config/")
    [[ ! -d "templates" ]] && missing_files+=("templates/")
    
    if [[ ${#missing_files[@]} -gt 0 ]]; then
        log_error "缺少必要文件: ${missing_files[*]}"
        exit 1
    fi
    
    log_info "文件检查通过"
}

# 创建临时打包目录
create_package() {
    log_info "创建部署包..."
    
    # 创建临时目录
    TEMP_DIR=$(mktemp -d)
    PROJECT_PACKAGE="$TEMP_DIR/cat-dog-project"
    
    mkdir -p "$PROJECT_PACKAGE"
    
    # 复制核心文件
    log_info "打包核心文件..."
    
    # Flask应用核心
    cp -r app/ "$PROJECT_PACKAGE/"
    cp -r ml/ "$PROJECT_PACKAGE/"
    cp -r config/ "$PROJECT_PACKAGE/"
    cp -r templates/ "$PROJECT_PACKAGE/"
    
    # 模型文件（如果存在）
    [[ -d "models" ]] && cp -r models/ "$PROJECT_PACKAGE/"
    
    # 核心文件
    cp run.py "$PROJECT_PACKAGE/"
    cp requirements.txt "$PROJECT_PACKAGE/"
    [[ -f ".env" ]] && cp .env "$PROJECT_PACKAGE/"
    [[ -f "init_db.py" ]] && cp init_db.py "$PROJECT_PACKAGE/"
    
    # 部署脚本
    cp deploy_ubuntu.sh "$PROJECT_PACKAGE/"
    
    echo "$PROJECT_PACKAGE"
}

# 传输文件到服务器
transfer_files() {
    local package_dir="$1"
    
    log_info "传输文件到服务器..."
    
    # 检查SSH连接
    if ! ssh -o ConnectTimeout=10 "$USERNAME@$SERVER_IP" "echo 'SSH连接成功'" >/dev/null 2>&1; then
        log_error "无法连接到服务器 $USERNAME@$SERVER_IP"
        log_info "请确保："
        log_info "1. 服务器IP地址正确"
        log_info "2. SSH服务已启动"
        log_info "3. 用户名正确"
        log_info "4. SSH密钥已配置或可以密码登录"
        exit 1
    fi
    
    # 在服务器上创建目录
    ssh "$USERNAME@$SERVER_IP" "mkdir -p $REMOTE_DIR"
    
    # 传输文件
    log_info "使用rsync传输文件..."
    if rsync -avz --progress "$package_dir/" "$USERNAME@$SERVER_IP:$REMOTE_DIR/"; then
        log_info "文件传输成功"
    else
        log_error "文件传输失败"
        exit 1
    fi
}

# 在服务器上执行部署
deploy_on_server() {
    log_info "在服务器上执行部署..."
    
    ssh "$USERNAME@$SERVER_IP" "
        cd $REMOTE_DIR
        chmod +x deploy_ubuntu.sh
        echo '开始在服务器上部署...'
        sudo ./deploy_ubuntu.sh
    "
}

# 清理临时文件
cleanup() {
    if [[ -n "$TEMP_DIR" && -d "$TEMP_DIR" ]]; then
        rm -rf "$TEMP_DIR"
        log_info "清理临时文件完成"
    fi
}

# 主函数
main() {
    # 设置退出时清理
    trap cleanup EXIT
    
    check_files
    
    PACKAGE_DIR=$(create_package)
    
    log_info "部署包创建完成: $PACKAGE_DIR"
    log_info "包大小: $(du -sh "$PACKAGE_DIR" | cut -f1)"
    
    transfer_files "$PACKAGE_DIR"
    
    log_info "文件传输完成"
    log_info "远程文件位置: $USERNAME@$SERVER_IP:$REMOTE_DIR"
    
    echo
    echo "=================================="
    echo "文件传输完成！"
    echo "=================================="
    echo "下一步："
    echo "1. 登录服务器: ssh $USERNAME@$SERVER_IP"
    echo "2. 进入目录: cd $REMOTE_DIR"
    echo "3. 执行部署: sudo ./deploy_ubuntu.sh"
    echo
    echo "或者自动部署（需要sudo权限）："
    read -p "是否立即在服务器上执行部署？(y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        deploy_on_server
    fi
}

# 执行主函数
main "$@"