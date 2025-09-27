@echo off
chcp 65001 >nul
REM =================================================================
REM 猫狗识别系统 - 服务器完整部署脚本
REM =================================================================

setlocal enabledelayedexpansion

echo.
echo =================================================================
echo        猫狗识别系统 Windows Server 2025 完整部署
echo =================================================================
echo.

REM 配置变量
set SOURCE_DIR=%~dp0
set TARGET_DIR=C:\CatDogApp
set PYTHON_PATH=python

echo 配置信息:
echo - 源目录: %SOURCE_DIR%
echo - 目标目录: %TARGET_DIR%
echo - Python路径: %PYTHON_PATH%
echo.

echo 按任意键开始部署，或 Ctrl+C 取消...
pause >nul

REM 执行部署步骤
call :create_target_directory
call :copy_project_files
call :check_python_environment
call :install_dependencies
call :create_directories
call :configure_environment
call :test_deployment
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

:create_target_directory
echo [INFO] 创建目标部署目录...
if exist "%TARGET_DIR%" (
    echo [WARN] 目标目录已存在，备份原目录...
    move "%TARGET_DIR%" "%TARGET_DIR%.backup.%date:~0,4%%date:~5,2%%date:~8,2%_%time:~0,2%%time:~3,2%%time:~6,2%" >nul 2>&1
)
mkdir "%TARGET_DIR%"
echo [INFO] 目标目录创建完成: %TARGET_DIR%
exit /b 0

:copy_project_files
echo [INFO] 复制项目文件...

REM 复制核心文件和目录
echo [INFO] 复制核心应用文件...
xcopy "%SOURCE_DIR%app" "%TARGET_DIR%\app\" /E /I /Y >nul
xcopy "%SOURCE_DIR%config" "%TARGET_DIR%\config\" /E /I /Y >nul
xcopy "%SOURCE_DIR%ml" "%TARGET_DIR%\ml\" /E /I /Y >nul
xcopy "%SOURCE_DIR%templates" "%TARGET_DIR%\templates\" /E /I /Y >nul
xcopy "%SOURCE_DIR%models" "%TARGET_DIR%\models\" /E /I /Y >nul

REM 复制重要文件
echo [INFO] 复制配置和启动文件...
copy "%SOURCE_DIR%requirements.txt" "%TARGET_DIR%\" >nul
copy "%SOURCE_DIR%run.py" "%TARGET_DIR%\" >nul
copy "%SOURCE_DIR%start_en.bat" "%TARGET_DIR%\" >nul
copy "%SOURCE_DIR%.env" "%TARGET_DIR%\" >nul
copy "%SOURCE_DIR%init_db.py" "%TARGET_DIR%\" >nul

REM 复制Windows部署相关文件
echo [INFO] 复制Windows部署脚本...
copy "%SOURCE_DIR%deploy_windows_native.bat" "%TARGET_DIR%\" >nul
copy "%SOURCE_DIR%manage_windows.ps1" "%TARGET_DIR%\" >nul
copy "%SOURCE_DIR%docker-compose.windows.yml" "%TARGET_DIR%\" >nul

REM 复制文档
echo [INFO] 复制部署文档...
copy "%SOURCE_DIR%WINDOWS_DEPLOYMENT_GUIDE.md" "%TARGET_DIR%\" >nul
copy "%SOURCE_DIR%SERVER_RECOMMENDATIONS.md" "%TARGET_DIR%\" >nul
copy "%SOURCE_DIR%README.md" "%TARGET_DIR%\" >nul

echo [INFO] 项目文件复制完成
exit /b 0

:check_python_environment
echo [INFO] 检查Python环境...
%PYTHON_PATH% --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python环境未找到，请确保Python已安装并在PATH中
    echo [INFO] 尝试使用Anaconda路径...
    set PYTHON_PATH=C:\Users\28067\anaconda3\python.exe
    if exist "%PYTHON_PATH%" (
        echo [INFO] 找到Anaconda Python: %PYTHON_PATH%
    ) else (
        echo [ERROR] 未找到可用的Python环境
        pause
        exit /b 1
    )
)

%PYTHON_PATH% --version
echo [INFO] Python环境检查通过
exit /b 0

:install_dependencies
echo [INFO] 安装Python依赖...
cd /d "%TARGET_DIR%"
%PYTHON_PATH% -m pip install --upgrade pip
%PYTHON_PATH% -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] 依赖安装失败
    pause
    exit /b 1
)
echo [INFO] 依赖安装完成
exit /b 0

:create_directories
echo [INFO] 创建必要目录...
cd /d "%TARGET_DIR%"
if not exist "uploads\images" mkdir uploads\images
if not exist "processed\images" mkdir processed\images
if not exist "logs" mkdir logs
if not exist "instance" mkdir instance
echo [INFO] 目录创建完成
exit /b 0

:configure_environment
echo [INFO] 配置环境...
cd /d "%TARGET_DIR%"

REM 配置防火墙
echo [INFO] 配置防火墙规则...
netsh advfirewall firewall add rule name="Allow CatDog HTTP" dir=in action=allow protocol=TCP localport=5000 >nul 2>&1

REM 初始化数据库
echo [INFO] 初始化数据库...
%PYTHON_PATH% init_db.py

echo [INFO] 环境配置完成
exit /b 0

:test_deployment
echo [INFO] 测试部署...
cd /d "%TARGET_DIR%"

REM 验证项目结构
if not exist "run.py" (
    echo [ERROR] 关键文件 run.py 不存在
    exit /b 1
)

if not exist "app" (
    echo [ERROR] app 目录不存在
    exit /b 1
)

if not exist "requirements.txt" (
    echo [ERROR] requirements.txt 不存在
    exit /b 1
)

echo [INFO] 部署验证通过
exit /b 0

:show_completion_info
echo.
echo ==================================================
echo                🎉 部署成功完成！
echo ==================================================
echo.
echo 部署位置: %TARGET_DIR%
echo.
echo 启动命令:
echo   开发模式: cd %TARGET_DIR% ^&^& start_en.bat dev
echo   生产模式: cd %TARGET_DIR% ^&^& start_en.bat prod
echo   直接启动: cd %TARGET_DIR% ^&^& python run.py
echo.
echo 访问地址:
echo   本地: http://localhost:5000
echo   服务器: http://服务器IP:5000
echo.
echo 管理工具:
echo   PowerShell管理: powershell -ExecutionPolicy Bypass -File manage_windows.ps1
echo   查看状态: manage_windows.ps1 -Action status
echo.
echo 重要提醒:
echo 1. 确保防火墙已允许端口5000
echo 2. 检查模型文件是否存在于 models/ 目录
echo 3. 根据需要修改 .env 配置文件
echo.
echo ==================================================
exit /b 0