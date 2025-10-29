#!/bin/bash
# =================================================================
# 猫狗识别系统 - Ubuntu服务器管理脚本
# =================================================================

set -e

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }
log_step() { echo -e "${BLUE}[STEP]${NC} $1"; }

# 配置变量
SERVICE_NAME="catdog"
DEPLOY_DIR="/opt/catdog"
SERVICE_USER="catdog"

# 显示帮助信息
show_help() {
    echo
    echo "================================================================="
    echo "     猫狗识别系统 Ubuntu 服务器管理工具"
    echo "================================================================="
    echo
    echo "使用方法: $0 <命令> [选项]"
    echo
    echo "可用命令:"
    echo "  status      - 查看服务状态"
    echo "  start       - 启动服务"
    echo "  stop        - 停止服务"
    echo "  restart     - 重启服务"
    echo "  logs        - 查看日志"
    echo "  monitor     - 实时监控"
    echo "  backup      - 备份数据"
    echo "  update      - 更新应用"
    echo "  health      - 健康检查"
    echo "  install     - 安装服务"
    echo "  uninstall   - 卸载服务"
    echo
    echo "示例:"
    echo "  $0 status"
    echo "  $0 logs -f"
    echo "  $0 backup"
    echo
}

# 检查是否为root或具有sudo权限
check_permissions() {
    if [[ $EUID -ne 0 ]] && ! sudo -n true 2>/dev/null; then
        log_error "此脚本需要root权限或sudo权限"
        exit 1
    fi
}

# 查看服务状态
check_status() {
    log_step "查看服务状态..."
    
    echo
    echo "=== 系统服务状态 ==="
    sudo systemctl status $SERVICE_NAME.service --no-pager || true
    
    echo
    echo "=== 端口监听状态 ==="
    sudo netstat -tlnp | grep ":5000 " || echo "端口5000未在监听"
    
    echo
    echo "=== 系统资源使用 ==="
    echo "CPU使用率:"
    top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print 100 - $1"%"}'
    
    echo
    echo "内存使用情况:"
    free -h
    
    echo
    echo "磁盘使用情况:"
    df -h | grep -E "/$|/opt"
    
    echo
    echo "=== 进程信息 ==="
    ps aux | grep -E "(python.*run\.py|$SERVICE_NAME)" | grep -v grep || echo "未找到相关进程"
}

# 启动服务
start_service() {
    log_step "启动服务..."
    sudo systemctl start $SERVICE_NAME.service
    sudo systemctl enable $SERVICE_NAME.service
    
    sleep 3
    if sudo systemctl is-active --quiet $SERVICE_NAME.service; then
        log_info "✅ 服务启动成功"
    else
        log_error "❌ 服务启动失败"
        sudo systemctl status $SERVICE_NAME.service
    fi
}

# 停止服务
stop_service() {
    log_step "停止服务..."
    sudo systemctl stop $SERVICE_NAME.service
    log_info "服务已停止"
}

# 重启服务
restart_service() {
    log_step "重启服务..."
    sudo systemctl restart $SERVICE_NAME.service
    
    sleep 3
    if sudo systemctl is-active --quiet $SERVICE_NAME.service; then
        log_info "✅ 服务重启成功"
    else
        log_error "❌ 服务重启失败"
        sudo systemctl status $SERVICE_NAME.service
    fi
}

# 查看日志
show_logs() {
    log_step "查看服务日志..."
    
    case "${2:-}" in
        -f|--follow)
            sudo journalctl -u $SERVICE_NAME.service -f
            ;;
        *)
            sudo journalctl -u $SERVICE_NAME.service -n 50 --no-pager
            ;;
    esac
}

# 实时监控
monitor_service() {
    log_step "启动实时监控..."
    
    while true; do
        clear
        echo "=== 实时监控 $(date) ==="
        echo
        
        # 服务状态
        echo "服务状态:"
        if sudo systemctl is-active --quiet $SERVICE_NAME.service; then
            echo "✅ 服务运行中"
        else
            echo "❌ 服务已停止"
        fi
        
        echo
        echo "系统资源:"
        echo -n "CPU: "
        top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print 100 - $1"%"}'
        echo -n "内存: "
        free | grep Mem | awk '{printf "%.1f%%\n", $3*100/$2}'
        
        echo
        echo "网络连接:"
        ss -tuln | grep ":5000 " | wc -l | awk '{print "端口5000连接数: " $1}'
        
        echo
        echo "最近日志:"
        sudo journalctl -u $SERVICE_NAME.service -n 5 --no-pager | tail -n +2
        
        echo
        echo "按 Ctrl+C 停止监控"
        sleep 5
    done
}

# 备份数据
backup_data() {
    log_step "备份重要数据..."
    
    BACKUP_DIR="/tmp/catdog-backup-$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$BACKUP_DIR"
    
    cd "$DEPLOY_DIR"
    
    # 备份数据库
    if [[ -f "instance/cat_dog_production.db" ]]; then
        cp "instance/cat_dog_production.db" "$BACKUP_DIR/"
        log_info "数据库已备份"
    fi
    
    # 备份上传文件
    if [[ -d "uploads" ]]; then
        tar -czf "$BACKUP_DIR/uploads.tar.gz" uploads/
        log_info "上传文件已备份"
    fi
    
    # 备份模型文件
    if [[ -d "models" ]]; then
        tar -czf "$BACKUP_DIR/models.tar.gz" models/
        log_info "模型文件已备份"
    fi
    
    # 备份配置文件
    if [[ -f ".env" ]]; then
        cp ".env" "$BACKUP_DIR/"
        log_info "配置文件已备份"
    fi
    
    # 创建最终备份包
    FINAL_BACKUP="/tmp/catdog-backup-$(date +%Y%m%d_%H%M%S).tar.gz"
    tar -czf "$FINAL_BACKUP" -C "$(dirname $BACKUP_DIR)" "$(basename $BACKUP_DIR)"
    rm -rf "$BACKUP_DIR"
    
    log_info "备份完成: $FINAL_BACKUP"
    log_info "备份大小: $(du -h $FINAL_BACKUP | cut -f1)"
}

# 更新应用
update_application() {
    log_step "更新应用..."
    
    # 停止服务
    sudo systemctl stop $SERVICE_NAME.service
    
    cd "$DEPLOY_DIR"
    
    # 备份当前版本
    BACKUP_DIR="$DEPLOY_DIR.backup.$(date +%Y%m%d_%H%M%S)"
    sudo cp -r "$DEPLOY_DIR" "$BACKUP_DIR"
    log_info "当前版本已备份到: $BACKUP_DIR"
    
    # 更新依赖
    sudo -u $SERVICE_USER bash -c "
        source venv/bin/activate
        pip install --upgrade pip
        pip install -r requirements.txt
    "
    
    # 重启服务
    sudo systemctl start $SERVICE_NAME.service
    
    if sudo systemctl is-active --quiet $SERVICE_NAME.service; then
        log_info "✅ 应用更新成功"
    else
        log_error "❌ 应用更新失败"
        log_info "正在恢复备份..."
        sudo systemctl stop $SERVICE_NAME.service
        sudo rm -rf "$DEPLOY_DIR"
        sudo mv "$BACKUP_DIR" "$DEPLOY_DIR"
        sudo systemctl start $SERVICE_NAME.service
    fi
}

# 健康检查
health_check() {
    log_step "执行健康检查..."
    
    local healthy=true
    
    # 检查服务状态
    if sudo systemctl is-active --quiet $SERVICE_NAME.service; then
        echo "✅ 系统服务运行正常"
    else
        echo "❌ 系统服务异常"
        healthy=false
    fi
    
    # 检查端口监听
    if sudo netstat -tlnp | grep ":5000 " >/dev/null; then
        echo "✅ 端口5000正在监听"
    else
        echo "❌ 端口5000未在监听"
        healthy=false
    fi
    
    # 检查HTTP响应
    if curl -f http://localhost:5000 >/dev/null 2>&1; then
        echo "✅ HTTP服务响应正常"
    else
        echo "❌ HTTP服务无响应"
        healthy=false
    fi
    
    # 检查磁盘空间
    DISK_USAGE=$(df / | awk 'NR==2{print $5}' | sed 's/%//')
    if [[ $DISK_USAGE -lt 90 ]]; then
        echo "✅ 磁盘空间充足 (${DISK_USAGE}%)"
    else
        echo "⚠️  磁盘空间不足 (${DISK_USAGE}%)"
        healthy=false
    fi
    
    # 检查内存使用
    MEMORY_USAGE=$(free | grep Mem | awk '{printf "%.0f", $3*100/$2}')
    if [[ $MEMORY_USAGE -lt 90 ]]; then
        echo "✅ 内存使用正常 (${MEMORY_USAGE}%)"
    else
        echo "⚠️  内存使用过高 (${MEMORY_USAGE}%)"
    fi
    
    echo
    if [[ $healthy == true ]]; then
        echo "🎉 系统健康状态: 良好"
    else
        echo "⚠️ 系统健康状态: 异常"
    fi
}

# 卸载服务
uninstall_service() {
    log_step "卸载服务..."
    
    read -p "确定要卸载猫狗识别服务吗？这将删除所有数据！(y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_info "取消卸载"
        return
    fi
    
    # 停止并禁用服务
    sudo systemctl stop $SERVICE_NAME.service || true
    sudo systemctl disable $SERVICE_NAME.service || true
    
    # 删除服务文件
    sudo rm -f /etc/systemd/system/$SERVICE_NAME.service
    sudo systemctl daemon-reload
    
    # 删除用户和目录
    sudo userdel -r $SERVICE_USER || true
    sudo rm -rf "$DEPLOY_DIR"
    
    # 删除Nginx配置（如果存在）
    sudo rm -f /etc/nginx/sites-available/catdog
    sudo rm -f /etc/nginx/sites-enabled/catdog
    
    log_info "服务卸载完成"
}

# 主函数
main() {
    case "${1:-help}" in
        status)
            check_status
            ;;
        start)
            start_service
            ;;
        stop)
            stop_service
            ;;
        restart)
            restart_service
            ;;
        logs)
            show_logs "$@"
            ;;
        monitor)
            monitor_service
            ;;
        backup)
            backup_data
            ;;
        update)
            update_application
            ;;
        health)
            health_check
            ;;
        uninstall)
            uninstall_service
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            log_error "未知命令: $1"
            show_help
            exit 1
            ;;
    esac
}

# 检查权限
check_permissions

# 执行主函数
main "$@"