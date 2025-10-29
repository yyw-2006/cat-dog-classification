@echo off
chcp 65001 >nul
echo 后门攻击实现测试
echo ====================
echo.

echo 测试文件结构:
dir /b BackDoorAttack\*.py
echo.

echo 测试README文件:
if exist BackDoorAttack\README.md (
    echo ✓ README.md 存在
) else (
    echo ✗ README.md 不存在
)
echo.

echo 测试各模块文件:
if exist BackDoorAttack\backdoor_attack.py (
    echo ✓ backdoor_attack.py 存在
) else (
    echo ✗ backdoor_attack.py 不存在
)

if exist BackDoorAttack\train_poisoned_model.py (
    echo ✓ train_poisoned_model.py 存在
) else (
    echo ✗ train_poisoned_model.py 不存在
)

if exist BackDoorAttack\test_backdoor.py (
    echo ✓ test_backdoor.py 存在
) else (
    echo ✗ test_backdoor.py 不存在
)

if exist BackDoorAttack\run_backdoor_attack.py (
    echo ✓ run_backdoor_attack.py 存在
) else (
    echo ✗ run_backdoor_attack.py 不存在
)

if exist BackDoorAttack\visualize_trigger.py (
    echo ✓ visualize_trigger.py 存在
) else (
    echo ✗ visualize_trigger.py 不存在
)

if exist BackDoorAttack\generate_report.py (
    echo ✓ generate_report.py 存在
) else (
    echo ✗ generate_report.py 不存在
)

echo.
echo 后门攻击实现测试完成！
echo 如果所有文件都存在，则实现完整。