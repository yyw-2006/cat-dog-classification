@echo off
chcp 65001 >nul
REM =================================================================
REM 猫狗识别系统 - Windows Server 2025 非Docker部署脚本
REM =================================================================

setlocal enabledelayedexpansion

echo.
echo =================================================================
echo    猫狗识别系统 Windows Server 2025 非Docker部署工具
echo =================================================================
echo.

REM 配置变量
set PYTHON_PATH=C:\Users\28067\anaconda3\python.exe
set PROJECT_DIR=D:\CatAndDog
set HOST=0.0.0.0
set PORT=5000

echo 配置信息:
echo - Python路径: %PYTHON_PATH%
echo - 项目目录: %PROJECT_DIR%
echo - 监听地址: %HOST%:%PORT%
echo.

REM 检查Python环境
call :check_python

REM 切换到项目目录
call :change_directory

REM 安装依赖
call :install_dependencies

REM 初始化系统
call :initialize_system

REM 启动服务
call :start_service

echo.
echo =================================================================
echo                     部署完成！🎉
echo =================================================================
echo 访问地址: http://localhost:%PORT%
echo 按 Ctrl+C 停止服务
echo =================================================================
pause
exit /b 0

REM =================================================================
REM 函数定义
REM =================================================================

:check_python
echo [INFO] 检查Python环境...
if not exist "%PYTHON_PATH%" (
    echo [ERROR] Python路径不存在: %PYTHON_PATH%
    echo [INFO] 尝试使用系统Python...
    set PYTHON_PATH=python
    python --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo [ERROR] 未找到可用的Python环境
        pause
        exit /b 1
    )
)

"%PYTHON_PATH%" --version
echo [INFO] Python环境检查通过
exit /b 0

:change_directory
echo [INFO] 切换到项目目录...
if not exist "%PROJECT_DIR%" (
    echo [ERROR] 项目目录不存在: %PROJECT_DIR%
    pause
    exit /b 1
)
cd /d "%PROJECT_DIR%"
echo [INFO] 当前目录: %CD%
exit /b 0

:install_dependencies
echo [INFO] 安装Python依赖...
"%PYTHON_PATH%" -m pip install --upgrade pip
"%PYTHON_PATH%" -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] 依赖安装失败
    pause
    exit /b 1
)
echo [INFO] 依赖安装完成
exit /b 0

:initialize_system
echo [INFO] 初始化系统...

REM 创建必要目录
if not exist "uploads\images" mkdir uploads\images
if not exist "processed\images" mkdir processed\images
if not exist "models" mkdir models
if not exist "logs" mkdir logs

REM 使用start.bat初始化（根据记忆信息）
if exist "start.bat" (
    echo [INFO] 运行系统初始化...
    start.bat init
    if %errorlevel% neq 0 (
        echo [WARN] 初始化命令执行失败，继续尝试直接启动...
    )
) else (
    echo [WARN] start.bat文件不存在，跳过初始化
)

echo [INFO] 系统初始化完成
exit /b 0

:start_service
echo [INFO] 启动Web服务...
echo [INFO] 启动命令: "%PYTHON_PATH%" run.py --host %HOST% --port %PORT%
echo.

REM 启动服务（根据记忆信息，支持直接运行）
"%PYTHON_PATH%" run.py --host %HOST% --port %PORT%

exit /b 0