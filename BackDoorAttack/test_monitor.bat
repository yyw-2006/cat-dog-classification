@echo off
chcp 65001 >nul
echo 测试后门模型训练监控脚本
echo ==========================

echo 检查监控脚本:
if exist BackDoorAttack\monitor_backdoor_training.py (
    echo ✓ monitor_backdoor_training.py 存在
) else (
    echo ✗ monitor_backdoor_training.py 不存在
)

echo.
echo 检查训练输出目录:
if exist BackDoorAttack\training_output (
    echo ✓ training_output 目录存在
    echo   目录内容:
    dir /b BackDoorAttack\training_output
) else (
    echo ⚠ training_output 目录不存在（训练可能尚未开始）
)

echo.
echo 监控脚本测试完成！