@echo off
chcp 65001 >nul
REM =================================================================
REM 猫狗识别系统 - Windows Server 2025 自动部署脚本
REM =================================================================

setlocal enabledelayedexpansion

REM 配置变量
set PROJECT_NAME=CatDogRecognition
set DEPLOY_DIR=C:\CatDogApp
set DOMAIN_NAME=%1
set EMAIL=%2

REM 颜色输出函数（Windows 10/11/Server 2025 支持）
set "ESC="

echo.
echo =================================================================
echo           猫狗识别系统 Windows Server 2025 部署工具
echo =================================================================
echo.

if "%DOMAIN_NAME%"=="" (
    echo 错误: 请提供域名参数！
    echo 使用方法: %0 yourdomain.com admin@yourdomain.com
    echo 示例: %0 example.com admin@example.com
    pause
    exit /b 1
)

if "%EMAIL%"=="" (
    set EMAIL=admin@%DOMAIN_NAME%
)

echo 配置信息:
echo - 域名: %DOMAIN_NAME%
echo - 邮箱: %EMAIL%
echo - 部署目录: %DEPLOY_DIR%
echo.
echo 按任意键开始部署，或 Ctrl+C 取消...
pause >nul

REM 检查管理员权限
call :check_admin

REM 执行部署步骤
call :log_info "开始部署猫狗识别系统..."
call :install_chocolatey
call :install_git
call :install_docker
call :prepare_project
call :configure_firewall
call :setup_environment
call :start_services
call :health_check
call :show_completion_info

echo.
echo =================================================================
echo                     部署完成！🎉
echo =================================================================
pause
exit /b 0

REM =================================================================
REM 函数定义
REM =================================================================

:log_info
echo [INFO] %~1
exit /b 0

:log_warn
echo [WARN] %~1
exit /b 0

:log_error
echo [ERROR] %~1
exit /b 0

:check_admin
REM 检查是否以管理员身份运行
net session >nul 2>&1
if %errorlevel% neq 0 (
    call :log_error "请以管理员身份运行此脚本！"
    echo 右键点击命令提示符，选择"以管理员身份运行"
    pause
    exit /b 1
)
call :log_info "管理员权限检查通过"
exit /b 0

:install_chocolatey
call :log_info "检查并安装 Chocolatey 包管理器..."
where choco >nul 2>&1
if %errorlevel% neq 0 (
    call :log_info "安装 Chocolatey..."
    powershell -Command "Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))"
    if %errorlevel% neq 0 (
        call :log_error "Chocolatey 安装失败"
        exit /b 1
    )
    REM 重新加载环境变量
    refreshenv
) else (
    call :log_info "Chocolatey 已安装，跳过"
)
exit /b 0

:install_git
call :log_info "检查并安装 Git..."
where git >nul 2>&1
if %errorlevel% neq 0 (
    call :log_info "安装 Git..."
    choco install git -y
    if %errorlevel% neq 0 (
        call :log_error "Git 安装失败"
        exit /b 1
    )
    refreshenv
) else (
    call :log_info "Git 已安装，跳过"
)
exit /b 0

:install_docker
call :log_info "检查并安装 Docker Desktop..."
where docker >nul 2>&1
if %errorlevel% neq 0 (
    call :log_info "准备安装 Docker Desktop..."
    
    REM 创建临时目录
    if not exist "C:\temp" mkdir "C:\temp"
    cd /d "C:\temp"
    
    REM 检查是否已下载安装文件
    if not exist "DockerDesktopInstaller.exe" (
        call :log_info "下载 Docker Desktop 安装程序..."
        powershell -Command "try { Invoke-WebRequest -Uri 'https://desktop.docker.com/win/main/amd64/Docker Desktop Installer.exe' -OutFile 'DockerDesktopInstaller.exe' -UseBasicParsing } catch { Write-Host '下载失败，请手动下载'; exit 1 }"
        if %errorlevel% neq 0 (
            call :log_error "下载失败，请手动下载 Docker Desktop"
            call :log_info "请访问 https://www.docker.com/products/docker-desktop/ 手动下载"
            pause
            exit /b 1
        )
    )
    
    call :log_info "安装 Docker Desktop（这可能需要几分钟）..."
    "DockerDesktopInstaller.exe" install --quiet
    
    if %errorlevel% neq 0 (
        call :log_error "Docker Desktop 安装失败"
        call :log_info "请手动安装 Docker Desktop，然后重新运行本脚本"
        pause
        exit /b 1
    )
    
    call :log_info "启动 Docker Desktop..."
    start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    
    call :log_info "等待 Docker 启动（这可能需要几分钟）..."
    timeout /t 60 /nobreak >nul
    
    REM 等待 Docker 完全启动
    set /a "timeout_counter=0"
    :wait_docker_loop
    docker version >nul 2>&1
    if %errorlevel% equ 0 goto docker_ready
    
    set /a "timeout_counter+=1"
    if %timeout_counter% gtr 30 (
        call :log_error "Docker 启动超时，请手动检查"
        pause
        exit /b 1
    )
    
    call :log_info "等待 Docker 启动中...（%timeout_counter%/30）"
    timeout /t 10 /nobreak >nul
    goto wait_docker_loop
    
    :docker_ready
    call :log_info "Docker 启动成功"
    
    REM 返回原目录
    cd /d "%~dp0"
) else (
    call :log_info "Docker 已安装，跳过"
)

REM 验证 Docker 和 Docker Compose
docker --version
docker-compose --version
exit /b 0

:prepare_project
call :log_info "准备项目文件..."

REM 创建部署目录
if not exist "%DEPLOY_DIR%" (
    mkdir "%DEPLOY_DIR%"
)

REM 复制项目文件
call :log_info "复制项目文件到 %DEPLOY_DIR%..."
xcopy /E /I /Y "%~dp0*" "%DEPLOY_DIR%\"

REM 切换到部署目录
cd /d "%DEPLOY_DIR%"

REM 创建必要的目录
mkdir uploads\images 2>nul
mkdir processed\images 2>nul
mkdir models 2>nul
mkdir logs 2>nul
mkdir docker\ssl 2>nul

call :log_info "项目文件准备完成"
exit /b 0

:configure_firewall
call :log_info "配置 Windows 防火墙..."

REM 允许 HTTP/HTTPS 流量
netsh advfirewall firewall add rule name="Allow HTTP" dir=in action=allow protocol=TCP localport=80
netsh advfirewall firewall add rule name="Allow HTTPS" dir=in action=allow protocol=TCP localport=443
netsh advfirewall firewall add rule name="Allow Flask App" dir=in action=allow protocol=TCP localport=5000

call :log_info "防火墙配置完成"
exit /b 0

:setup_environment
call :log_info "配置环境文件..."

REM 复制并修改环境配置
copy ".env.production" ".env" >nul

REM 使用 PowerShell 修改配置文件
powershell -Command "(Get-Content '.env') -replace 'your-domain.com', '%DOMAIN_NAME%' | Set-Content '.env'"
powershell -Command "(Get-Content 'docker\nginx.production.conf') -replace 'your-domain.com', '%DOMAIN_NAME%' | Set-Content 'docker\nginx.production.conf'"

call :log_info "环境配置完成"
exit /b 0

:start_services
call :log_info "构建并启动服务..."

REM 构建 Docker 镜像
docker-compose -f docker-compose.production.yml build
if %errorlevel% neq 0 (
    call :log_error "Docker 镜像构建失败"
    exit /b 1
)

REM 启动服务
docker-compose -f docker-compose.production.yml up -d
if %errorlevel% neq 0 (
    call :log_error "服务启动失败"
    exit /b 1
)

call :log_info "等待服务启动..."
timeout /t 30 /nobreak >nul

call :log_info "服务启动完成"
exit /b 0

:health_check
call :log_info "执行健康检查..."

REM 检查容器状态
docker-compose -f docker-compose.production.yml ps

REM 检查服务可用性
powershell -Command "try { Invoke-WebRequest -Uri 'http://localhost:5000' -UseBasicParsing -TimeoutSec 10 | Out-Null; Write-Host '✅ HTTP 服务正常' } catch { Write-Host '❌ HTTP 服务异常' }"

call :log_info "健康检查完成"
exit /b 0

:show_completion_info
echo.
echo ==================================================
echo                🎉 部署成功完成！
echo ==================================================
echo.
echo 访问地址:
echo   本地访问: http://localhost:5000
echo   域名访问: http://%DOMAIN_NAME% (需配置DNS)
echo.
echo 管理命令:
echo   查看状态: docker-compose -f docker-compose.production.yml ps
echo   查看日志: docker-compose -f docker-compose.production.yml logs -f
echo   重启服务: docker-compose -f docker-compose.production.yml restart
echo   停止服务: docker-compose -f docker-compose.production.yml down
echo.
echo 重要提醒:
echo 1. 请修改 .env 文件中的 SECRET_KEY
echo 2. 确保已上传训练好的模型文件到 models\ 目录
echo 3. 配置域名 DNS 解析指向此服务器
echo 4. 考虑配置 SSL 证书以启用 HTTPS
echo.
echo 文件位置:
echo   项目目录: %DEPLOY_DIR%
echo   配置文件: %DEPLOY_DIR%\.env
echo   日志目录: %DEPLOY_DIR%\logs
echo.
echo ==================================================
exit /b 0