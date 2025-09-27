# 🚀 猫狗识别系统 - 快速部署指南

## 📋 部署前准备清单

### 1. 基础资源准备
- [ ] **云服务器**：2核4G内存，40G硬盘，Ubuntu 20.04 LTS
- [ ] **域名**：已购买并完成备案（国内）
- [ ] **安全组**：开放22、80、443端口
- [ ] **SSH密钥**：配置无密码登录

### 2. 本地准备
- [ ] 项目代码已准备完成
- [ ] 训练好的模型文件已放入 `models/` 目录
- [ ] 修改 `.env.production` 中的关键配置

## ⚡ 一键部署（推荐）

### 步骤1：上传项目到服务器
```bash
# 打包项目（在本地执行）
tar -czf cat-dog-project.tar.gz .

# 上传到服务器
scp cat-dog-project.tar.gz username@your-server-ip:/home/username/

# 登录服务器并解压
ssh username@your-server-ip
cd /home/username
tar -xzf cat-dog-project.tar.gz
cd CatAndDog
```

### 步骤2：执行一键部署
```bash
# 设置域名和邮箱后执行
DOMAIN_NAME=yourdomain.com EMAIL=admin@yourdomain.com ./deploy.sh
```

### 步骤3：等待部署完成
部署脚本会自动完成：
- ✅ 安装 Docker 和 Docker Compose
- ✅ 配置防火墙
- ✅ 获取 SSL 证书
- ✅ 启动所有服务
- ✅ 配置健康检查

## 🔧 手动部署（高级用户）

### 1. 安装基础环境
```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 重新登录使用户组生效
newgrp docker
```

### 2. 配置项目
```bash
# 复制生产环境配置
cp .env.production .env

# 修改配置文件
nano .env  # 修改SECRET_KEY、DOMAIN_NAME等

# 创建必要目录
mkdir -p uploads/images processed/images models logs/nginx docker/ssl
```

### 3. 配置SSL证书
```bash
# 执行SSL配置脚本
chmod +x setup_ssl.sh
./setup_ssl.sh yourdomain.com admin@yourdomain.com
```

### 4. 启动服务
```bash
# 修改Nginx配置中的域名
sed -i 's/your-domain.com/yourdomain.com/g' docker/nginx.production.conf

# 构建并启动服务
docker-compose -f docker-compose.production.yml build
docker-compose -f docker-compose.production.yml up -d
```

## 🔍 部署验证

### 基础功能测试
```bash
# 检查服务状态
docker-compose -f docker-compose.production.yml ps

# 检查健康状态
curl http://localhost/health
curl https://yourdomain.com/health

# 检查主页
curl -I https://yourdomain.com
```

### 功能测试
1. 访问 `https://yourdomain.com`
2. 上传一张猫或狗的图片
3. 查看预测结果
4. 检查统计页面

## 📊 监控和维护

### 启动监控服务
```bash
# 启动完整监控栈
docker-compose -f docker-compose.monitoring.yml up -d

# 访问监控界面
# Grafana: http://your-server-ip:3000 (admin/admin123)
# Prometheus: http://your-server-ip:9090
```

### 日常维护
```bash
# 使用监控脚本
chmod +x monitor.sh
./monitor.sh

# 查看日志
docker-compose -f docker-compose.production.yml logs -f

# 重启服务
docker-compose -f docker-compose.production.yml restart

# 备份数据
tar -czf backup-$(date +%Y%m%d).tar.gz uploads/ models/ cat_dog_production.db
```

## 🚨 故障排除

### 常见问题及解决方案

1. **端口被占用**
   ```bash
   sudo netstat -tlnp | grep :80
   sudo netstat -tlnp | grep :443
   # 停止占用端口的进程
   ```

2. **SSL证书问题**
   ```bash
   # 重新获取证书
   sudo certbot renew --force-renewal
   # 重新运行SSL配置脚本
   ./setup_ssl.sh yourdomain.com admin@yourdomain.com
   ```

3. **模型加载失败**
   ```bash
   # 检查模型文件
   ls -la models/
   # 查看应用日志
   docker-compose -f docker-compose.production.yml logs web
   ```

4. **内存不足**
   ```bash
   # 增加swap
   sudo fallocate -l 2G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   ```

## 📞 获取帮助

### 日志位置
- 应用日志：`logs/app.log`
- Nginx日志：`logs/nginx/`
- Docker日志：`docker-compose logs`

### 重要命令
```bash
# 查看所有容器状态
docker ps -a

# 查看系统资源
htop
df -h
free -h

# 查看网络连接
ss -tuln | grep -E ':(80|443|5000)'
```

## 🎉 部署成功！

部署完成后，你的猫狗识别系统将在以下地址可用：
- **主站**：https://yourdomain.com
- **监控**：http://your-server-ip:3000 (如已启用)

记得：
1. 定期备份数据
2. 监控系统资源
3. 更新SSL证书
4. 保持系统安全更新

---

🔐 **安全提醒**：
- 修改所有默认密码
- 定期更新系统补丁
- 监控异常访问
- 备份重要数据