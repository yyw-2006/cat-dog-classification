# =================================================================
# 猫狗识别系统 - 云服务器部署指南
# =================================================================

## 🚀 快速部署指南

### 准备工作

1. **购买云服务器**
   - 推荐配置：2核4G内存，40G硬盘
   - 操作系统：Ubuntu 20.04 LTS 或 CentOS 7/8
   - 开放端口：22(SSH)、80(HTTP)、443(HTTPS)

2. **域名准备**
   - 购买域名并完成备案（国内云服务商）
   - 将域名 A 记录指向服务器公网 IP

3. **文件上传**
   ```bash
   # 将项目文件上传到服务器
   scp -r /path/to/CatAndDog username@your-server-ip:/home/username/
   ```

### 自动化部署

1. **登录服务器**
   ```bash
   ssh username@your-server-ip
   cd /home/username/CatAndDog
   ```

2. **赋予执行权限**
   ```bash
   chmod +x deploy.sh
   ```

3. **执行部署脚本**
   ```bash
   # 设置你的域名和邮箱
   DOMAIN_NAME=yourdomain.com EMAIL=admin@yourdomain.com ./deploy.sh
   ```

### 手动部署（如果自动脚本失败）

1. **安装 Docker**
   ```bash
   # Ubuntu
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   sudo usermod -aG docker $USER
   
   # 重新登录或执行
   newgrp docker
   ```

2. **安装 Docker Compose**
   ```bash
   sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
   sudo chmod +x /usr/local/bin/docker-compose
   ```

3. **配置环境**
   ```bash
   # 复制生产环境配置
   cp .env.production .env
   
   # 修改配置（替换域名）
   nano .env
   
   # 创建必要目录
   mkdir -p uploads/images processed/images models logs/nginx docker/ssl
   ```

4. **配置 SSL 证书**
   ```bash
   # 安装 Certbot
   sudo apt install certbot  # Ubuntu
   # 或
   sudo yum install certbot  # CentOS
   
   # 获取证书
   sudo certbot certonly --standalone \
     --email admin@yourdomain.com \
     --agree-tos \
     -d yourdomain.com \
     -d www.yourdomain.com
   
   # 复制证书
   sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem docker/ssl/cert.pem
   sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem docker/ssl/key.pem
   sudo chown $USER:$USER docker/ssl/*
   ```

5. **启动服务**
   ```bash
   # 修改 Nginx 配置中的域名
   sed -i 's/your-domain.com/yourdomain.com/g' docker/nginx.production.conf
   
   # 构建并启动
   docker-compose -f docker-compose.production.yml build
   docker-compose -f docker-compose.production.yml up -d
   ```

## 🔧 配置说明

### 环境变量配置

编辑 `.env` 文件：

```bash
# 必须修改的配置
SECRET_KEY=生成一个复杂的密钥
DOMAIN_NAME=your-actual-domain.com

# 可选配置
MAX_FILE_SIZE=16777216     # 最大文件上传大小
ML_CONFIDENCE_THRESHOLD=0.5 # 模型置信度阈值
MAX_PREDICTION_RATE=10      # 每分钟最大预测次数
```

### Nginx 配置

编辑 `docker/nginx.production.conf`，确保域名正确：
```nginx
server_name yourdomain.com www.yourdomain.com;
```

## 📊 监控和维护

### 查看服务状态
```bash
# 查看容器状态
docker-compose -f docker-compose.production.yml ps

# 查看日志
docker-compose -f docker-compose.production.yml logs -f

# 查看特定服务日志
docker-compose -f docker-compose.production.yml logs -f web
```

### 常用管理命令
```bash
# 重启服务
docker-compose -f docker-compose.production.yml restart

# 更新应用
git pull
docker-compose -f docker-compose.production.yml build
docker-compose -f docker-compose.production.yml up -d

# 停止服务
docker-compose -f docker-compose.production.yml down

# 备份数据
tar -czf backup-$(date +%Y%m%d).tar.gz uploads/ models/ cat_dog_production.db
```

### 性能监控
```bash
# 系统资源
htop
df -h
free -h

# Docker 资源
docker stats

# 应用日志
tail -f logs/app.log
```

## 🛡️ 安全配置

### 防火墙设置
```bash
# Ubuntu (UFW)
sudo ufw enable
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# CentOS (Firewalld)
sudo firewall-cmd --permanent --add-service=ssh
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

### SSL 证书自动续期
```bash
# 添加到 crontab
crontab -e

# 添加以下行
0 12 * * * /usr/bin/certbot renew --quiet && docker-compose -f /path/to/project/docker-compose.production.yml restart nginx
```

## 🚨 故障排除

### 常见问题

1. **服务无法启动**
   ```bash
   # 检查端口占用
   sudo netstat -tlnp | grep :80
   sudo netstat -tlnp | grep :443
   
   # 检查 Docker 日志
   docker-compose -f docker-compose.production.yml logs
   ```

2. **SSL 证书问题**
   ```bash
   # 检查证书是否有效
   openssl x509 -in docker/ssl/cert.pem -text -noout
   
   # 重新获取证书
   sudo certbot renew --force-renewal
   ```

3. **模型加载失败**
   ```bash
   # 检查模型文件
   ls -la models/
   
   # 查看应用日志
   docker-compose -f docker-compose.production.yml logs web
   ```

### 性能优化

1. **增加 Worker 数量**
   ```bash
   # 编辑 docker-compose.production.yml
   environment:
     - WORKERS=8  # 根据 CPU 核心数调整
   ```

2. **配置 Redis 缓存**
   ```bash
   # 在 .env 中启用 Redis
   CACHE_TYPE=redis
   REDIS_URL=redis://redis:6379/0
   ```

## 📋 部署检查清单

- [ ] 云服务器已购买并配置
- [ ] 域名已购买并指向服务器 IP
- [ ] 防火墙已正确配置
- [ ] Docker 和 Docker Compose 已安装
- [ ] SSL 证书已配置
- [ ] 环境变量已正确设置
- [ ] 服务已成功启动
- [ ] 健康检查通过
- [ ] 监控和日志正常
- [ ] 备份策略已制定

## 🔗 相关链接

- 阿里云服务器：https://ecs.console.aliyun.com
- 腾讯云服务器：https://console.cloud.tencent.com/cvm
- Let's Encrypt SSL：https://letsencrypt.org
- Docker 官方文档：https://docs.docker.com
- Nginx 配置指南：https://nginx.org/en/docs