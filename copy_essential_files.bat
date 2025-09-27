@echo off
chcp 65001 >nul
REM =================================================================
REM 猫狗识别系统 - 核心文件拷贝脚本
REM 只拷贝运行必需的文件到服务器
REM =================================================================

setlocal enabledelayedexpansion

echo.
echo =================================================================
echo           猫狗识别系统核心文件拷贝工具
echo =================================================================
echo.

REM 配置变量
set SOURCE_DIR=%~dp0
set TARGET_DIR=C:\CatDogApp
set BACKUP_DATE=%date:~0,4%%date:~5,2%%date:~8,2%_%time:~0,2%%time:~3,2%%time:~6,2%

echo 配置信息:
echo - 源目录: %SOURCE_DIR%
echo - 目标目录: %TARGET_DIR%
echo.

echo 将拷贝以下核心文件:
echo [✓] Flask应用代码 (app/)
echo [✓] 机器学习模块 (ml/)
echo [✓] 配置文件 (config/, .env)
echo [✓] 启动文件 (run.py, init_db.py)
echo [✓] 前端模板 (templates/)
echo [✓] 模型文件 (models/)
echo [✓] 依赖清单 (requirements.txt)
echo.
echo [✗] 跳过开发文件 (训练脚本、测试文件、Git等)
echo.

echo 按任意键开始拷贝，或 Ctrl+C 取消...
pause >nul

REM 创建目标目录
call :create_target_directory

REM 拷贝核心文件
call :copy_core_files

REM 创建运行时目录
call :create_runtime_directories

REM 验证拷贝结果
call :verify_copy

echo.
echo =================================================================
echo                   拷贝完成！🎉
echo =================================================================
echo.
echo 目标位置: %TARGET_DIR%
echo 下一步: 在服务器上运行 python run.py 启动服务
echo.
pause
exit /b 0

REM =================================================================
REM 函数定义
REM =================================================================

:create_target_directory
echo [INFO] 准备目标目录...
if exist "%TARGET_DIR%" (
    echo [WARN] 目标目录已存在，创建备份...
    if exist "%TARGET_DIR%.backup.%BACKUP_DATE%" (
        rmdir /s /q "%TARGET_DIR%.backup.%BACKUP_DATE%"
    )
    move "%TARGET_DIR%" "%TARGET_DIR%.backup.%BACKUP_DATE%" >nul 2>&1
)
mkdir "%TARGET_DIR%"
echo [INFO] 目标目录创建完成
exit /b 0

:copy_core_files
echo [INFO] 拷贝核心应用文件...

REM 1. Flask应用核心
if exist "%SOURCE_DIR%app" (
    echo [INFO] 拷贝 Flask 应用代码...
    xcopy "%SOURCE_DIR%app" "%TARGET_DIR%\app\" /E /I /Y >nul
    echo [✓] app/ - Flask应用核心
) else (
    echo [ERROR] app/ 目录不存在
)

REM 2. 机器学习模块
if exist "%SOURCE_DIR%ml" (
    echo [INFO] 拷贝机器学习模块...
    xcopy "%SOURCE_DIR%ml" "%TARGET_DIR%\ml\" /E /I /Y >nul
    echo [✓] ml/ - TensorFlow模型服务
) else (
    echo [ERROR] ml/ 目录不存在
)

REM 3. 配置文件
if exist "%SOURCE_DIR%config" (
    echo [INFO] 拷贝配置文件...
    xcopy "%SOURCE_DIR%config" "%TARGET_DIR%\config\" /E /I /Y >nul
    echo [✓] config/ - 项目配置
) else (
    echo [ERROR] config/ 目录不存在
)

REM 4. 前端模板
if exist "%SOURCE_DIR%templates" (
    echo [INFO] 拷贝前端模板...
    xcopy "%SOURCE_DIR%templates" "%TARGET_DIR%\templates\" /E /I /Y >nul
    echo [✓] templates/ - HTML模板
) else (
    echo [ERROR] templates/ 目录不存在
)

REM 5. 模型文件
if exist "%SOURCE_DIR%models" (
    echo [INFO] 拷贝模型文件...
    xcopy "%SOURCE_DIR%models" "%TARGET_DIR%\models\" /E /I /Y >nul
    echo [✓] models/ - 训练好的模型
) else (
    echo [WARN] models/ 目录不存在，将在服务器创建
    mkdir "%TARGET_DIR%\models"
)

echo [INFO] 拷贝核心文件...
REM 6. 主要文件
if exist "%SOURCE_DIR%run.py" (
    copy "%SOURCE_DIR%run.py" "%TARGET_DIR%\" >nul
    echo [✓] run.py - 主启动文件
) else (
    echo [ERROR] run.py 不存在
)

if exist "%SOURCE_DIR%requirements.txt" (
    copy "%SOURCE_DIR%requirements.txt" "%TARGET_DIR%\" >nul
    echo [✓] requirements.txt - 依赖清单
) else (
    echo [ERROR] requirements.txt 不存在
)

if exist "%SOURCE_DIR%.env" (
    copy "%SOURCE_DIR%.env" "%TARGET_DIR%\" >nul
    echo [✓] .env - 环境配置
) else (
    echo [WARN] .env 不存在，使用默认配置
)

if exist "%SOURCE_DIR%init_db.py" (
    copy "%SOURCE_DIR%init_db.py" "%TARGET_DIR%\" >nul
    echo [✓] init_db.py - 数据库初始化
) else (
    echo [WARN] init_db.py 不存在
)

echo [INFO] 核心文件拷贝完成
exit /b 0

:create_runtime_directories
echo [INFO] 创建运行时目录...
cd /d "%TARGET_DIR%"

mkdir "uploads\images" 2>nul
echo [✓] uploads/images/ - 用户上传目录

mkdir "processed\images" 2>nul
echo [✓] processed/images/ - 处理后图片目录

mkdir "logs" 2>nul
echo [✓] logs/ - 应用日志目录

mkdir "instance" 2>nul
echo [✓] instance/ - 数据库文件目录

echo [INFO] 运行时目录创建完成
exit /b 0

:verify_copy
echo [INFO] 验证拷贝结果...
cd /d "%TARGET_DIR%"

set VERIFY_FAILED=0

if not exist "run.py" (
    echo [ERROR] 缺少关键文件: run.py
    set VERIFY_FAILED=1
)

if not exist "app" (
    echo [ERROR] 缺少关键目录: app/
    set VERIFY_FAILED=1
)

if not exist "ml" (
    echo [ERROR] 缺少关键目录: ml/
    set VERIFY_FAILED=1
)

if not exist "config" (
    echo [ERROR] 缺少关键目录: config/
    set VERIFY_FAILED=1
)

if not exist "templates" (
    echo [ERROR] 缺少关键目录: templates/
    set VERIFY_FAILED=1
)

if not exist "requirements.txt" (
    echo [ERROR] 缺少关键文件: requirements.txt
    set VERIFY_FAILED=1
)

if %VERIFY_FAILED% equ 0 (
    echo [✓] 验证通过 - 所有核心文件已成功拷贝
) else (
    echo [ERROR] 验证失败 - 部分核心文件缺失
)

echo.
echo 文件夹大小统计:
for /f "tokens=3" %%a in ('dir "%TARGET_DIR%" /-c ^| find "个文件"') do echo 总计: %%a 字节

exit /b 0