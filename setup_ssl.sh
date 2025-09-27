#!/bin/bash

# =================================================================
# SSL证书配置脚本
# =================================================================

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 配置变量
DOMAIN_NAME="${1:-your-domain.com}"
EMAIL="${2:-admin@your-domain.com}"
SSL_DIR="docker/ssl"

if [[ $DOMAIN_NAME == "your-domain.com" ]]; then
    log_error "请提供有效的域名！"
    echo "使用方法: $0 yourdomain.com admin@yourdomain.com"
    exit 1
fi

# 创建SSL目录
mkdir -p $SSL_DIR

# 检查是否有现有证书
if [[ -f "$SSL_DIR/cert.pem" && -f "$SSL_DIR/key.pem" ]]; then
    log_warn "发现现有SSL证书"
    read -p "是否要重新生成？(y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_info "保持现有证书"
        exit 0
    fi
fi

# 方法1: 使用 Let's Encrypt (推荐)
setup_letsencrypt() {
    log_info "使用 Let's Encrypt 获取免费SSL证书..."
    
    # 检查 certbot 是否安装
    if ! command -v certbot &> /dev/null; then
        log_info "安装 Certbot..."
        if command -v apt &> /dev/null; then
            sudo apt update
            sudo apt install -y certbot
        elif command -v yum &> /dev/null; then
            sudo yum install -y certbot
        else
            log_error "无法安装 Certbot，请手动安装"
            return 1
        fi
    fi
    
    # 停止可能占用80端口的服务
    log_info "临时停止Web服务..."
    docker-compose -f docker-compose.production.yml stop nginx || true
    
    # 获取证书
    log_info "获取SSL证书..."
    sudo certbot certonly \
        --standalone \
        --email $EMAIL \
        --agree-tos \
        --no-eff-email \
        --domains $DOMAIN_NAME,www.$DOMAIN_NAME
    
    # 复制证书
    log_info "复制证书文件..."
    sudo cp /etc/letsencrypt/live/$DOMAIN_NAME/fullchain.pem $SSL_DIR/cert.pem
    sudo cp /etc/letsencrypt/live/$DOMAIN_NAME/privkey.pem $SSL_DIR/key.pem
    
    # 设置权限
    sudo chown $USER:$USER $SSL_DIR/*
    chmod 600 $SSL_DIR/*
    
    # 设置自动续期
    setup_auto_renewal
    
    log_info "Let's Encrypt SSL证书配置完成！"
}

# 方法2: 生成自签名证书（测试用）
setup_self_signed() {
    log_warn "生成自签名SSL证书（仅用于测试）..."
    
    # 生成私钥
    openssl genrsa -out $SSL_DIR/key.pem 2048
    
    # 生成证书
    openssl req -new -x509 -key $SSL_DIR/key.pem -out $SSL_DIR/cert.pem -days 365 \
        -subj "/C=CN/ST=Beijing/L=Beijing/O=Test/OU=Test/CN=$DOMAIN_NAME"
    
    log_warn "自签名证书生成完成（浏览器会显示不安全警告）"
}

# 设置自动续期
setup_auto_renewal() {
    log_info "设置SSL证书自动续期..."
    
    # 创建续期脚本
    cat > ssl_renew.sh << EOF
#!/bin/bash
certbot renew --quiet
if [ \$? -eq 0 ]; then
    cp /etc/letsencrypt/live/$DOMAIN_NAME/fullchain.pem $SSL_DIR/cert.pem
    cp /etc/letsencrypt/live/$DOMAIN_NAME/privkey.pem $SSL_DIR/key.pem
    chown $USER:$USER $SSL_DIR/*
    docker-compose -f docker-compose.production.yml restart nginx
    echo "SSL证书已更新: \$(date)"
fi
EOF
    
    chmod +x ssl_renew.sh
    
    # 添加到 crontab
    (crontab -l 2>/dev/null; echo "0 3 * * * $(pwd)/ssl_renew.sh >> $(pwd)/logs/ssl_renewal.log 2>&1") | crontab -
    
    log_info "自动续期已配置（每天凌晨3点检查）"
}

# 验证证书
verify_certificate() {
    log_info "验证SSL证书..."
    
    if [[ -f "$SSL_DIR/cert.pem" && -f "$SSL_DIR/key.pem" ]]; then
        # 检查证书内容
        CERT_DOMAIN=$(openssl x509 -in $SSL_DIR/cert.pem -text -noout | grep "Subject:" | grep -o "CN=[^,]*" | cut -d= -f2)
        CERT_EXPIRY=$(openssl x509 -in $SSL_DIR/cert.pem -enddate -noout | cut -d= -f2)
        
        log_info "证书域名: $CERT_DOMAIN"
        log_info "证书过期时间: $CERT_EXPIRY"
        
        # 验证私钥和证书匹配
        CERT_HASH=$(openssl x509 -in $SSL_DIR/cert.pem -pubkey -noout -outform pem | sha256sum)
        KEY_HASH=$(openssl pkey -in $SSL_DIR/key.pem -pubout -outform pem | sha256sum)
        
        if [[ "$CERT_HASH" == "$KEY_HASH" ]]; then
            log_info "✅ SSL证书验证成功"
            return 0
        else
            log_error "❌ 证书和私钥不匹配"
            return 1
        fi
    else
        log_error "❌ 证书文件不存在"
        return 1
    fi
}

# 主函数
main() {
    log_info "开始配置SSL证书..."
    log_info "域名: $DOMAIN_NAME"
    log_info "邮箱: $EMAIL"
    
    echo "选择SSL证书类型:"
    echo "1) Let's Encrypt 免费证书 (推荐)"
    echo "2) 自签名证书 (仅测试用)"
    read -p "请选择 (1-2): " choice
    
    case $choice in
        1)
            setup_letsencrypt
            ;;
        2)
            setup_self_signed
            ;;
        *)
            log_error "无效选择"
            exit 1
            ;;
    esac
    
    # 验证证书
    if verify_certificate; then
        log_info "🎉 SSL证书配置完成！"
        
        # 重启nginx服务
        if docker-compose -f docker-compose.production.yml ps | grep nginx; then
            log_info "重启Nginx服务..."
            docker-compose -f docker-compose.production.yml restart nginx
        fi
        
        log_info "现在可以通过 https://$DOMAIN_NAME 访问你的网站"
    else
        log_error "SSL证书配置失败！"
        exit 1
    fi
}

# 执行主函数
main "$@"