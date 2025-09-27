@echo off
REM =================================================================
REM 猫狗识别系统 Windows 服务启动脚本
REM =================================================================

setlocal

REM 设置项目目录
set PROJECT_DIR=C:\CatDogApp
set LOG_FILE=%PROJECT_DIR%\logs\service.log

REM 创建日志目录
if not exist "%PROJECT_DIR%\logs" mkdir "%PROJECT_DIR%\logs"

REM 记录启动时间
echo [%date% %time%] 正在启动猫狗识别服务... >> "%LOG_FILE%"

REM 切换到项目目录
cd /d "%PROJECT_DIR%"

REM 检查 Docker 是否运行
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [%date% %time%] Docker 未运行，正在启动... >> "%LOG_FILE%"
    
    REM 启动 Docker Desktop
    start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    
    REM 等待 Docker 启动
    :wait_docker
    timeout /t 10 /nobreak >nul
    docker info >nul 2>&1
    if %errorlevel% neq 0 (
        echo [%date% %time%] 等待 Docker 启动中... >> "%LOG_FILE%"
        goto wait_docker
    )
    
    echo [%date% %time%] Docker 启动完成 >> "%LOG_FILE%"
)

REM 启动应用服务
echo [%date% %time%] 启动应用容器... >> "%LOG_FILE%"
docker-compose -f docker-compose.windows.yml up -d >> "%LOG_FILE%" 2>&1

if %errorlevel% equ 0 (
    echo [%date% %time%] 猫狗识别服务启动成功 >> "%LOG_FILE%"
    echo 猫狗识别服务已启动
    echo 访问地址: http://localhost:5000
) else (
    echo [%date% %time%] 猫狗识别服务启动失败 >> "%LOG_FILE%"
    echo 服务启动失败，请检查日志: %LOG_FILE%
)

endlocal