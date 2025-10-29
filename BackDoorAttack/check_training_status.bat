@echo off
chcp 65001 >nul
echo 检查后门模型训练状态
echo ====================

echo 训练输出目录内容:
dir BackDoorAttack\training_output

echo.
echo 检查关键文件:

if exist BackDoorAttack\training_output\best_model.h5 (
    echo ✅ 最佳模型文件存在
    for %%A in (BackDoorAttack\training_output\best_model.h5) do (
        set size=%%~zA
        set /a sizeMB=!size! / 1048576
        echo    大小: !sizeMB! MB
    )
) else (
    echo ❌ 最佳模型文件不存在
)

if exist BackDoorAttack\training_output\final_model.h5 (
    echo ✅ 最终模型文件存在
) else (
    echo ⚠ 最终模型文件不存在
)

if exist BackDoorAttack\training_output\training_history.json (
    echo ✅ 训练历史文件存在
) else (
    echo ❌ 训练历史文件不存在
)

if exist BackDoorAttack\training_output\training_curves.png (
    echo ✅ 训练曲线文件存在
) else (
    echo ❌ 训练曲线文件不存在
)

if exist BackDoorAttack\training_output\training_config.json (
    echo ✅ 训练配置文件存在
) else (
    echo ❌ 训练配置文件不存在
)

echo.
echo 💡 建议:
echo    - 如果缺少训练历史和曲线文件，可能需要重新运行训练
echo    - 可以使用 'python BackDoorAttack/train_poisoned_model.py' 重新训练
echo    - 或运行完整的后门攻击流程: 'python BackDoorAttack/run_backdoor_attack.py'