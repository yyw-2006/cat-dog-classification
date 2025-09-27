@echo off
chcp 65001 >nul
REM =================================================================
REM 猫狗识别系统 - Ubuntu部署文件打包脚本
REM =================================================================

echo.
echo =================================================================
echo           猫狗识别系统 Ubuntu 部署文件打包工具
echo =================================================================
echo.

set SERVER_IP=120.24.20.159
set USERNAME=root
set TEMP_DIR=%TEMP%\cat-dog-deploy-%date:~0,4%%date:~5,2%%date:~8,2%_%time:~0,2%%time:~3,2%%time:~6,2%

echo 目标服务器: %USERNAME%@%SERVER_IP%
echo 临时目录: %TEMP_DIR%
echo.

REM 创建临时目录
echo [INFO] 创建临时打包目录...
mkdir "%TEMP_DIR%" 2>nul

REM 检查必要文件
echo [INFO] 检查必要文件...
if not exist "run.py" (
    echo [ERROR] 缺少文件: run.py
    goto :error
)
if not exist "requirements.txt" (
    echo [ERROR] 缺少文件: requirements.txt
    goto :error
)
if not exist "app" (
    echo [ERROR] 缺少目录: app/
    goto :error
)

REM 复制文件
echo [INFO] 复制项目文件...
xcopy "app" "%TEMP_DIR%\app\" /E /I /Y >nul
xcopy "ml" "%TEMP_DIR%\ml\" /E /I /Y >nul
xcopy "config" "%TEMP_DIR%\config\" /E /I /Y >nul
xcopy "templates" "%TEMP_DIR%\templates\" /E /I /Y >nul

if exist "models" (
    xcopy "models" "%TEMP_DIR%\models\" /E /I /Y >nul
    echo [INFO] 已复制 models/ 目录
)

copy "run.py" "%TEMP_DIR%\" >nul
copy "requirements.txt" "%TEMP_DIR%\" >nul
copy "deploy_ubuntu.sh" "%TEMP_DIR%\" >nul
copy "manage_ubuntu.sh" "%TEMP_DIR%\" >nul

if exist ".env" (
    copy ".env" "%TEMP_DIR%\" >nul
    echo [INFO] 已复制 .env 配置文件
)
if exist "init_db.py" (
    copy "init_db.py" "%TEMP_DIR%\" >nul
    echo [INFO] 已复制 init_db.py
)

echo [INFO] 文件复制完成
echo.

REM 显示下一步操作
echo =================================================================
echo                    文件打包完成！
echo =================================================================
echo.
echo 文件已打包到: %TEMP_DIR%
echo.
echo 下一步操作：
echo.
echo 方法1 - 使用Git Bash传输（推荐）：
echo   1. 右键点击项目文件夹，选择 "Git Bash Here"
echo   2. 执行: cd "%TEMP_DIR%"
echo   3. 执行: scp -r * %USERNAME%@%SERVER_IP%:/data/cat-dog-project/
echo   4. 执行: ssh %USERNAME%@%SERVER_IP%
echo   5. 在服务器执行: cd /data/cat-dog-project ^&^& chmod +x *.sh ^&^& ./deploy_ubuntu.sh
echo.
echo 方法2 - 使用WinSCP传输：
echo   1. 打开WinSCP，连接到 %USERNAME%@%SERVER_IP%
echo   2. 将 %TEMP_DIR% 中的所有文件上传到 /data/cat-dog-project/
echo   3. 使用SSH连接服务器: ssh %USERNAME%@%SERVER_IP%
echo   4. 在服务器执行: cd /data/cat-dog-project ^&^& chmod +x *.sh ^&^& ./deploy_ubuntu.sh
echo.
echo 方法3 - 手动传输：
echo   1. 将 %TEMP_DIR% 中的文件压缩为zip
echo   2. 通过任何方式传输到Ubuntu服务器
echo   3. 在服务器解压并执行部署脚本
echo.
echo =================================================================

echo.
echo 按任意键打开临时目录...
pause >nul
explorer "%TEMP_DIR%"
goto :end

:error
echo [ERROR] 部署准备失败，请检查项目文件完整性
pause
exit /b 1

:end
echo.
echo 脚本执行完成
pause