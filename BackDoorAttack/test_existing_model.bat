@echo off
chcp 65001 >nul
echo 测试现有后门模型
echo ==================

echo 检查模型文件:
if exist BackDoorAttack\training_output\best_model.h5 (
    echo ✅ 最佳模型文件存在
    for %%A in (BackDoorAttack\training_output\best_model.h5) do (
        set size=%%~zA
        set /a sizeMB=!size! / 1048576
        echo    大小: !sizeMB! MB
    )
) else (
    echo ❌ 最佳模型文件不存在
    goto :end
)

echo.
echo 检查其他相关文件:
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

echo.
echo 💡 建议:
echo    - 如果模型文件存在但缺少训练历史和曲线文件，可以直接测试模型
echo    - 运行 'python BackDoorAttack/test_backdoor.py' 测试后门效果
echo    - 如果测试失败，可能需要重新训练模型

:end
echo.
echo 测试完成！