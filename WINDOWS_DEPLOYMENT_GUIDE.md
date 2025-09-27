# 🖥️ Windows Server 2025 部署指南

## 📋 Windows Server 部署准备

### 系统要求
- **操作系统**: Windows Server 2025
- **内存**: 最低4GB，推荐8GB
- **硬盘**: 最低40GB可用空间
- **网络**: 公网IP和域名（可选）
- **权限**: 管理员权限

### 预装软件要求
- PowerShell 5.1+ 或 PowerShell Core 7+
- .NET Framework 4.8+
- Windows Defender 防火墙配置

## 🚀 快速部署步骤

### 步骤1: 安装 Docker Desktop for Windows

1. **下载 Docker Desktop**
   ```powershell
   # 使用 PowerShell 下载 Docker Desktop
   Invoke-WebRequest -Uri "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe" -OutFile "DockerDesktopInstaller.exe"
   
   # 或者手动下载
   # 访问: https://www.docker.com/products/docker-desktop/
   ```

2. **安装 Docker Desktop**
   ```powershell
   # 以管理员身份运行安装程序
   Start-Process -FilePath "DockerDesktopInstaller.exe" -ArgumentList "install", "--quiet" -Wait
   
   # 重启系统（如果需要）
   # Restart-Computer -Force
   ```

3. **启动并配置 Docker**
   ```powershell
   # 启动 Docker Desktop（通过开始菜单或命令）
   Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
   
   # 等待 Docker 启动完成，验证安装
   docker --version
   docker-compose --version
   ```

### 步骤2: 安装 Git（如果未安装）

```powershell
# 使用 Chocolatey 安装 Git
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# 安装 Git
choco install git -y

# 或者手动下载安装
# 访问: https://git-scm.com/download/win
```

### 步骤3: 准备项目文件

1. **创建项目目录**
   ```powershell
   # 创建项目根目录
   New-Item -ItemType Directory -Path "C:\CatDogApp" -Force
   cd "C:\CatDogApp"
   
   # 如果项目在本地，直接复制
   # Copy-Item -Path "D:\CatAndDog\*" -Destination "C:\CatDogApp\" -Recurse
   
   # 如果项目在 Git 仓库
   # git clone https://github.com/yourusername/cat-dog-recognition.git .
   ```

2. **复制项目文件**
   ```powershell
   # 从当前项目目录复制到部署目录
   Copy-Item -Path "D:\CatAndDog\*" -Destination "C:\CatDogApp\" -Recurse -Force
   ```

### 步骤4: 配置环境文件

```powershell
# 复制生产环境配置
Copy-Item -Path ".env.production" -Destination ".env"

# 编辑配置文件
notepad .env
```

编辑 `.env` 文件，修改以下配置：
```env
# Windows 路径配置
UPLOAD_FOLDER=uploads/images
PROCESSED_FOLDER=processed/images
MODEL_FOLDER=models

# 域名配置（如果有）
DOMAIN_NAME=your-domain.com
HOST=0.0.0.0
PORT=5000

# 安全配置
SECRET_KEY=your-super-secret-production-key-change-this
```

### 步骤5: 配置防火墙

```powershell
# 允许 HTTP 和 HTTPS 流量
New-NetFirewallRule -DisplayName "Allow HTTP" -Direction Inbound -Protocol TCP -LocalPort 80
New-NetFirewallRule -DisplayName "Allow HTTPS" -Direction Inbound -Protocol TCP -LocalPort 443
New-NetFirewallRule -DisplayName "Allow Flask App" -Direction Inbound -Protocol TCP -LocalPort 5000

# 查看防火墙规则
Get-NetFirewallRule | Where-Object {$_.DisplayName -like "*HTTP*" -or $_.DisplayName -like "*Flask*"}
```

### 步骤6: 启动应用

```powershell
# 构建 Docker 镜像
docker-compose -f docker-compose.production.yml build

# 启动服务
docker-compose -f docker-compose.production.yml up -d

# 查看服务状态
docker-compose -f docker-compose.production.yml ps

# 查看日志
docker-compose -f docker-compose.production.yml logs -f
```

## 🔧 Windows 特定配置

### IIS 反向代理配置（可选）

如果你想使用 IIS 作为反向代理：

1. **安装 IIS 和 ARR**
   ```powershell
   # 启用 IIS 功能
   Enable-WindowsOptionalFeature -Online -FeatureName IIS-WebServerRole, IIS-WebServer, IIS-CommonHttpFeatures, IIS-HttpErrors, IIS-HttpLogging, IIS-RequestFiltering, IIS-StaticContent

   # 下载并安装 Application Request Routing (ARR)
   # 访问: https://www.iis.net/downloads/microsoft/application-request-routing
   ```

2. **配置 web.config**
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <configuration>
     <system.webServer>
       <rewrite>
         <rules>
           <rule name="Reverse Proxy to Flask" stopProcessing="true">
             <match url="(.*)" />
             <action type="Rewrite" url="http://localhost:5000/{R:1}" />
           </rule>
         </rules>
       </rewrite>
     </system.webServer>
   </configuration>
   ```

### Windows 服务配置

创建 Windows 服务来管理应用：

```powershell
# 创建服务管理脚本
@'
$serviceName = "CatDogRecognition"
$serviceDisplayName = "Cat Dog Recognition Service"
$serviceDescription = "AI-powered cat and dog recognition web service"
$executablePath = "C:\CatDogApp\start_service.bat"

# 创建服务
New-Service -Name $serviceName -DisplayName $serviceDisplayName -Description $serviceDescription -BinaryPathName $executablePath -StartupType Automatic
'@ | Out-File -FilePath "create_service.ps1" -Encoding UTF8

# 运行脚本创建服务
.\create_service.ps1
```

## 📦 SSL 证书配置（Windows）

### 使用 win-acme 获取 Let's Encrypt 证书

```powershell
# 下载 win-acme
Invoke-WebRequest -Uri "https://github.com/win-acme/win-acme/releases/latest/download/win-acme.v2.x.x.x.x64.trimmed.zip" -OutFile "win-acme.zip"

# 解压
Expand-Archive -Path "win-acme.zip" -DestinationPath "C:\win-acme"

# 运行证书获取
cd "C:\win-acme"
.\wacs.exe --target manual --host your-domain.com --store certificatestore --installation iis
```

### 配置 Docker 使用证书

```powershell
# 导出证书（需要管理员权限）
$cert = Get-ChildItem -Path Cert:\LocalMachine\My | Where-Object {$_.Subject -like "*your-domain.com*"}
$certPath = "C:\CatDogApp\docker\ssl"
New-Item -ItemType Directory -Path $certPath -Force

# 导出证书和私钥
Export-Certificate -Cert $cert -FilePath "$certPath\cert.crt"
# 注意：私钥导出需要特殊处理，建议使用 OpenSSL 或其他工具
```

## 🔍 监控和管理

### Windows 性能监控

```powershell
# 查看系统资源使用
Get-Process | Sort-Object CPU -Descending | Select-Object -First 10
Get-Counter "\Memory\Available MBytes"
Get-Counter "\Processor(_Total)\% Processor Time"

# Docker 容器监控
docker stats

# 查看应用日志
Get-Content -Path "logs\app.log" -Tail 50 -Wait
```

### 定时任务配置

```powershell
# 创建日志清理任务
$action = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-File C:\CatDogApp\cleanup_logs.ps1"
$trigger = New-ScheduledTaskTrigger -Daily -At "02:00"
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Hours 1)

Register-ScheduledTask -TaskName "CatDog-LogCleanup" -Action $action -Trigger $trigger -Settings $settings -Description "Clean up application logs"
```

## 🛠️ 故障排除

### 常见问题解决

1. **Docker 启动失败**
   ```powershell
   # 检查 Hyper-V 是否启用
   Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V

   # 启用 Hyper-V（需要重启）
   Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All

   # 检查 WSL 2
   wsl --list --verbose
   wsl --set-default-version 2
   ```

2. **端口被占用**
   ```powershell
   # 查看端口占用
   netstat -ano | findstr :80
   netstat -ano | findstr :443
   netstat -ano | findstr :5000

   # 杀死占用进程
   taskkill /PID <进程ID> /F
   ```

3. **权限问题**
   ```powershell
   # 检查当前用户权限
   whoami /priv

   # 以管理员身份运行 PowerShell
   Start-Process PowerShell -Verb RunAs
   ```

### 日志查看

```powershell
# 应用日志
Get-Content "logs\app.log" -Tail 100

# Docker 日志
docker-compose -f docker-compose.production.yml logs --tail=100

# Windows 事件日志
Get-EventLog -LogName Application -Source "Docker" -Newest 50
```

## 🚀 性能优化

### Windows Server 优化

```powershell
# 优化内存管理
Set-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management" -Name "LargeSystemCache" -Value 1

# 优化网络性能
netsh int tcp set global autotuninglevel=normal
netsh int tcp set global chimney=enabled
netsh int tcp set global rss=enabled

# 优化磁盘性能
fsutil behavior set DisableLastAccess 1
```

### Docker 优化

```powershell
# 配置 Docker 资源限制
# 编辑 %USERPROFILE%\.docker\daemon.json
@'
{
  "experimental": false,
  "debug": false,
  "log-level": "info",
  "max-concurrent-downloads": 3,
  "max-concurrent-uploads": 5,
  "storage-driver": "windowsfilter"
}
'@ | Out-File -FilePath "$env:USERPROFILE\.docker\daemon.json" -Encoding UTF8
```

## 📋 部署检查清单

- [ ] Windows Server 2025 系统已准备
- [ ] Docker Desktop 已安装并运行
- [ ] 项目文件已复制到服务器
- [ ] 环境配置文件已修改
- [ ] 防火墙规则已配置
- [ ] Docker 服务已启动
- [ ] SSL 证书已配置（如需要）
- [ ] 监控系统已设置
- [ ] 备份策略已制定

## 🎯 快速启动命令

```powershell
# 一键启动脚本
cd C:\CatDogApp
docker-compose -f docker-compose.production.yml up -d
echo "服务已启动，访问地址: http://localhost:5000"
echo "查看状态: docker-compose -f docker-compose.production.yml ps"
echo "查看日志: docker-compose -f docker-compose.production.yml logs -f"
```

这样你就可以在 Windows Server 2025 上成功部署猫狗识别系统了！🎉