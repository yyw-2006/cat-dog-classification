@echo off
chcp 65001 >nul
echo 后门攻击脚本修复测试
echo ======================

echo 测试数据集结构:
if exist dataset\Cat (
    echo ✓ Cat目录存在
) else (
    echo ✗ Cat目录不存在
)

if exist dataset\Dog (
    echo ✓ Dog目录存在
) else (
    echo ✗ Dog目录不存在
)

echo.
echo 测试后门攻击脚本文件:
if exist BackDoorAttack\backdoor_attack.py (
    echo ✓ backdoor_attack.py 存在
) else (
    echo ✗ backdoor_attack.py 不存在
)

echo.
echo 测试目录结构:
echo dataset目录内容:
dir /b dataset

echo.
echo BackDoorAttack目录内容:
dir /b BackDoorAttack

echo.
echo 后门攻击脚本修复测试完成！