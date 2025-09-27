#!/bin/bash

# =================================================================
# 系统监控和日志管理脚本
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

# 功能菜单
show_menu() {
    echo "=================================="
    echo "   系统监控和日志管理工具"
    echo "=================================="
    echo "1. 查看系统状态"
    echo "2. 查看服务日志"
    echo "3. 监控系统资源"
    echo "4. 清理日志文件"
    echo "5. 备份重要数据"
    echo "6. 生成系统报告"
    echo "7. 启动监控服务"
    echo "8. 配置日志轮转"
    echo "0. 退出"
    echo "=================================="
}

# 查看系统状态
check_system_status() {
    log_step "检查系统状态..."
    
    echo "=== 容器状态 ==="
    docker-compose -f docker-compose.production.yml ps
    
    echo -e "\n=== 系统资源 ==="
    echo "CPU使用率:"
    top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print 100 - $1"%"}'
    
    echo -e "\n内存使用情况:"
    free -h
    
    echo -e "\n磁盘使用情况:"
    df -h
    
    echo -e "\n网络连接:"
    ss -tuln | grep -E ':(80|443|5000|6379)'
    
    echo -e "\n容器资源使用:"
    docker stats --no-stream
}

# 查看服务日志
check_logs() {
    echo "选择要查看的日志:"
    echo "1. Web应用日志"
    echo "2. Nginx日志"
    echo "3. Redis日志"
    echo "4. 系统日志"
    echo "5. 所有服务日志"
    
    read -p "请选择 (1-5): " choice
    
    case $choice in
        1)
            log_info "查看Web应用日志..."
            docker-compose -f docker-compose.production.yml logs -f --tail=100 web
            ;;
        2)
            log_info "查看Nginx日志..."
            if [[ -f "logs/nginx/access.log" ]]; then
                tail -f logs/nginx/access.log
            else
                docker-compose -f docker-compose.production.yml logs -f --tail=100 nginx
            fi
            ;;
        3)
            log_info "查看Redis日志..."
            docker-compose -f docker-compose.production.yml logs -f --tail=100 redis
            ;;
        4)
            log_info "查看系统日志..."
            sudo journalctl -f -u docker
            ;;
        5)
            log_info "查看所有服务日志..."
            docker-compose -f docker-compose.production.yml logs -f --tail=50
            ;;
        *)
            log_error "无效选择"
            ;;
    esac
}

# 监控系统资源
monitor_resources() {
    log_step "实时监控系统资源..."
    
    echo "按 Ctrl+C 停止监控"
    
    while true; do
        clear
        echo "=== 系统资源监控 $(date) ==="
        
        # CPU使用率
        echo "CPU使用率:"
        top -bn1 | grep "Cpu(s)"
        
        # 内存使用
        echo -e "\n内存使用:"
        free -h | grep -E "Mem|Swap"
        
        # 磁盘I/O
        echo -e "\n磁盘使用:"
        df -h | grep -E "/$|/home"
        
        # 网络流量
        echo -e "\n网络连接:"
        ss -tuln | grep -E ':(80|443|5000)' | wc -l | awk '{print "活跃连接数: " $1}'
        
        # Docker容器状态
        echo -e "\nDocker容器资源:"
        docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"
        
        sleep 5
    done
}

# 清理日志文件
cleanup_logs() {
    log_step "清理日志文件..."
    
    echo "选择清理选项:"
    echo "1. 清理应用日志 (保留最近7天)"
    echo "2. 清理Docker日志"
    echo "3. 清理系统日志"
    echo "4. 全部清理"
    
    read -p "请选择 (1-4): " choice
    
    case $choice in
        1)
            log_info "清理应用日志..."
            find logs/ -name "*.log" -mtime +7 -delete
            ;;
        2)
            log_info "清理Docker日志..."
            docker system prune -f
            docker volume prune -f
            ;;
        3)
            log_info "清理系统日志..."
            sudo journalctl --vacuum-time=7d
            ;;
        4)
            log_info "全部清理..."
            find logs/ -name "*.log" -mtime +7 -delete
            docker system prune -f
            sudo journalctl --vacuum-time=7d
            ;;
        *)
            log_error "无效选择"
            ;;
    esac
    
    log_info "清理完成"
}

# 备份重要数据
backup_data() {
    log_step "备份重要数据..."
    
    BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p $BACKUP_DIR
    
    log_info "创建备份目录: $BACKUP_DIR"
    
    # 备份数据库
    if [[ -f "cat_dog_production.db" ]]; then
        cp cat_dog_production.db $BACKUP_DIR/
        log_info "数据库已备份"
    fi
    
    # 备份上传的文件
    if [[ -d "uploads" ]]; then
        tar -czf $BACKUP_DIR/uploads.tar.gz uploads/
        log_info "上传文件已备份"
    fi
    
    # 备份模型文件
    if [[ -d "models" ]]; then
        tar -czf $BACKUP_DIR/models.tar.gz models/
        log_info "模型文件已备份"
    fi
    
    # 备份配置文件
    tar -czf $BACKUP_DIR/config.tar.gz .env docker/ config/
    log_info "配置文件已备份"
    
    # 生成备份清单
    ls -la $BACKUP_DIR > $BACKUP_DIR/backup_list.txt
    
    # 压缩整个备份
    tar -czf backups/backup_$(date +%Y%m%d_%H%M%S).tar.gz -C backups $(basename $BACKUP_DIR)
    rm -rf $BACKUP_DIR
    
    log_info "备份完成: backups/backup_$(date +%Y%m%d_%H%M%S).tar.gz"
}

# 生成系统报告
generate_report() {
    log_step "生成系统报告..."
    
    REPORT_FILE="reports/system_report_$(date +%Y%m%d_%H%M%S).txt"
    mkdir -p reports
    
    {
        echo "========================================"
        echo "系统状态报告 - $(date)"
        echo "========================================"
        
        echo -e "\n=== 系统信息 ==="
        uname -a
        cat /etc/os-release
        
        echo -e "\n=== 资源使用情况 ==="
        echo "CPU使用率:"
        top -bn1 | grep "Cpu(s)"
        echo -e "\n内存使用:"
        free -h
        echo -e "\n磁盘使用:"
        df -h
        
        echo -e "\n=== Docker容器状态 ==="
        docker-compose -f docker-compose.production.yml ps
        
        echo -e "\n=== 服务状态 ==="
        systemctl status docker
        
        echo -e "\n=== 网络连接 ==="
        ss -tuln | grep -E ':(80|443|5000|6379)'
        
        echo -e "\n=== 最近错误日志 ==="
        if [[ -f "logs/app.log" ]]; then
            tail -20 logs/app.log | grep -i error || echo "无错误日志"
        fi
        
        echo -e "\n=== 磁盘空间预警 ==="
        df -h | awk '$5 > 80 {print "警告: " $6 " 分区使用率 " $5}'
        
    } > $REPORT_FILE
    
    log_info "系统报告已生成: $REPORT_FILE"
}

# 启动监控服务
start_monitoring() {
    log_step "启动监控服务..."
    
    # 创建监控配置目录
    mkdir -p monitoring/{grafana/{dashboards,datasources},prometheus}
    
    # 启动监控服务
    docker-compose -f docker-compose.monitoring.yml up -d
    
    log_info "监控服务已启动"
    log_info "Grafana: http://localhost:3000 (admin/admin123)"
    log_info "Prometheus: http://localhost:9090"
    log_info "cAdvisor: http://localhost:8080"
}

# 配置日志轮转
setup_log_rotation() {
    log_step "配置日志轮转..."
    
    # 创建logrotate配置
    sudo tee /etc/logrotate.d/catdog << EOF
/home/$USER/CatAndDog/logs/*.log {
    daily
    missingok
    rotate 7
    compress
    delaycompress
    notifempty
    copytruncate
    postrotate
        docker-compose -f /home/$USER/CatAndDog/docker-compose.production.yml restart web nginx
    endscript
}
EOF
    
    log_info "日志轮转配置完成"
    
    # 测试配置
    sudo logrotate -d /etc/logrotate.d/catdog
}

# 主函数
main() {
    while true; do
        show_menu
        read -p "请选择操作 (0-8): " choice
        
        case $choice in
            1) check_system_status ;;
            2) check_logs ;;
            3) monitor_resources ;;
            4) cleanup_logs ;;
            5) backup_data ;;
            6) generate_report ;;
            7) start_monitoring ;;
            8) setup_log_rotation ;;
            0) 
                log_info "退出监控工具"
                exit 0
                ;;
            *)
                log_error "无效选择，请重新输入"
                ;;
        esac
        
        echo -e "\n按回车键继续..."
        read
    done
}

# 执行主函数
main "$@"