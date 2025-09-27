# =================================================================
# 域名配置和DNS设置指南
# =================================================================

## 🌐 域名配置步骤

### 1. 购买域名

**国内域名注册商：**
- 阿里云万网：https://wanwang.aliyun.com
- 腾讯云：https://cloud.tencent.com/product/domain
- 华为云：https://www.huaweicloud.com/product/domain.html
- 西部数码：https://www.west.cn

**国外域名注册商：**
- Namecheap：https://www.namecheap.com
- GoDaddy：https://www.godaddy.com
- Cloudflare：https://www.cloudflare.com/products/registrar

### 2. DNS解析配置

#### 获取服务器IP地址
```bash
# 在云服务器上查看公网IP
curl ifconfig.me
# 或
curl ipinfo.io/ip
```

#### 配置DNS记录

登录域名管理后台，添加以下DNS记录：

```
类型    主机记录    记录值          TTL
A       @          服务器公网IP     600
A       www        服务器公网IP     600
CNAME   *          yourdomain.com   600
```

**示例配置：**
```
A       @          123.45.67.89     600
A       www        123.45.67.89     600
CNAME   *          example.com      600
```

#### 验证DNS解析
```bash
# 检查A记录
nslookup yourdomain.com
dig yourdomain.com

# 检查WWW记录
nslookup www.yourdomain.com
dig www.yourdomain.com
```

### 3. 域名备案（国内必须）

如果使用国内云服务商，需要完成域名备案：

1. **准备材料**
   - 域名证书
   - 身份证正反面
   - 营业执照（企业）
   - 网站建设方案书

2. **备案流程**
   - 在云服务商备案系统提交申请
   - 等待初审（1-3个工作日）
   - 工信部审核（7-20个工作日）
   - 备案成功

3. **备案期间**
   - 域名无法正常访问
   - 可以先使用服务器IP测试

## 🔧 SSL证书配置

### 自动配置SSL证书
```bash
# 使用提供的脚本
chmod +x setup_ssl.sh
./setup_ssl.sh yourdomain.com admin@yourdomain.com
```

### 手动配置Let's Encrypt证书

1. **安装Certbot**
   ```bash
   # Ubuntu/Debian
   sudo apt update
   sudo apt install certbot
   
   # CentOS/RHEL
   sudo yum install certbot
   ```

2. **获取证书**
   ```bash
   sudo certbot certonly --standalone \
     --email admin@yourdomain.com \
     --agree-tos \
     -d yourdomain.com \
     -d www.yourdomain.com
   ```

3. **配置自动续期**
   ```bash
   # 编辑crontab
   crontab -e
   
   # 添加续期任务
   0 3 * * * /usr/bin/certbot renew --quiet && docker-compose restart nginx
   ```

### 配置自定义SSL证书

如果有购买的SSL证书：

1. **准备证书文件**
   - `certificate.crt` - 证书文件
   - `private.key` - 私钥文件
   - `ca_bundle.crt` - 证书链（可选）

2. **合并证书链**
   ```bash
   cat certificate.crt ca_bundle.crt > docker/ssl/cert.pem
   cp private.key docker/ssl/key.pem
   ```

3. **设置权限**
   ```bash
   chmod 600 docker/ssl/*
   chown $USER:$USER docker/ssl/*
   ```

## 🔍 域名解析检查工具

### 在线检查工具
- DNS检查：https://tool.chinaz.com/dns
- SSL检查：https://www.ssllabs.com/ssltest
- 网站测速：https://www.17ce.com

### 命令行检查
```bash
# DNS解析检查
dig yourdomain.com
nslookup yourdomain.com 8.8.8.8

# SSL证书检查
openssl s_client -connect yourdomain.com:443 -servername yourdomain.com

# 网站可用性检查
curl -I https://yourdomain.com
```

## 📋 域名配置检查清单

### 基础配置
- [ ] 域名已购买
- [ ] DNS解析已配置
- [ ] A记录指向正确IP
- [ ] WWW记录已配置
- [ ] DNS解析生效（通常需要0-24小时）

### 备案相关（国内）
- [ ] 域名备案已完成
- [ ] 备案信息与实际使用一致
- [ ] 网站内容符合备案要求

### SSL证书
- [ ] SSL证书已获取
- [ ] 证书文件权限正确
- [ ] HTTPS访问正常
- [ ] 自动续期已配置
- [ ] HTTP自动跳转HTTPS

### 安全配置
- [ ] 安全头已配置
- [ ] HTTPS强制跳转
- [ ] 证书链完整
- [ ] 弱密码套件已禁用

## 🚨 常见问题解决

### DNS解析不生效
```bash
# 检查本地DNS缓存
sudo systemctl flush-dns  # Ubuntu
ipconfig /flushdns         # Windows

# 使用不同DNS服务器测试
nslookup yourdomain.com 8.8.8.8      # Google DNS
nslookup yourdomain.com 114.114.114.114  # 国内DNS
```

### SSL证书问题
```bash
# 检查证书有效性
openssl x509 -in docker/ssl/cert.pem -text -noout

# 检查证书过期时间
openssl x509 -in docker/ssl/cert.pem -enddate -noout

# 检查私钥和证书匹配
openssl x509 -in docker/ssl/cert.pem -pubkey -noout -outform pem | sha256sum
openssl pkey -in docker/ssl/key.pem -pubout -outform pem | sha256sum
```

### 网站无法访问
```bash
# 检查端口开放
telnet yourdomain.com 80
telnet yourdomain.com 443

# 检查服务状态
docker-compose -f docker-compose.production.yml ps
docker-compose -f docker-compose.production.yml logs nginx
```

## 📊 性能优化建议

### CDN配置
使用CDN加速静态资源访问：
- 阿里云CDN：https://cdn.console.aliyun.com
- 腾讯云CDN：https://console.cloud.tencent.com/cdn
- Cloudflare：https://www.cloudflare.com

### DNS优化
- 使用多个DNS服务商
- 配置智能DNS解析
- 启用DNS预解析

### 监控配置
- 配置域名监控
- 设置SSL证书到期提醒
- 监控网站可用性

## 📞 技术支持

如果遇到问题，可以：
1. 查看部署日志
2. 检查域名解析状态
3. 验证SSL证书配置
4. 联系云服务商技术支持

记住：域名解析生效通常需要几分钟到24小时，请耐心等待。