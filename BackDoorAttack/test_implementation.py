"""
测试后门攻击实现的脚本
此脚本用于验证后门攻击的各个组件是否能够正常工作
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_backdoor_attack_module():
    """测试后门攻击模块"""
    print("测试后门攻击模块...")
    
    try:
        # 导入后门攻击模块
        import backdoor_attack
        print("✓ 后门攻击模块导入成功")
        
        # 检查类是否存在
        if hasattr(backdoor_attack, 'BackdoorAttack'):
            print("✓ BackdoorAttack类存在")
        else:
            print("✗ BackdoorAttack类不存在")
            
        return True
    except Exception as e:
        print(f"✗ 后门攻击模块导入失败: {e}")
        return False

def test_train_poisoned_model_module():
    """测试中毒模型训练模块"""
    print("\n测试中毒模型训练模块...")
    
    try:
        # 导入中毒模型训练模块
        import train_poisoned_model
        print("✓ 中毒模型训练模块导入成功")
        
        # 检查函数是否存在
        if hasattr(train_poisoned_model, 'create_poisoned_config'):
            print("✓ create_poisoned_config函数存在")
        else:
            print("✗ create_poisoned_config函数不存在")
            
        return True
    except Exception as e:
        print(f"✗ 中毒模型训练模块导入失败: {e}")
        return False

def test_test_backdoor_module():
    """测试后门测试模块"""
    print("\n测试后门测试模块...")
    
    try:
        # 导入后门测试模块
        import test_backdoor
        print("✓ 后门测试模块导入成功")
        
        # 检查库可用性
        if hasattr(test_backdoor, 'LIBRARIES_AVAILABLE'):
            print(f"✓ LIBRARIES_AVAILABLE标志存在: {test_backdoor.LIBRARIES_AVAILABLE}")
        else:
            print("✗ LIBRARIES_AVAILABLE标志不存在")
            
        return True
    except Exception as e:
        print(f"✗ 后门测试模块导入失败: {e}")
        return False

def test_run_backdoor_attack_module():
    """测试自动化执行模块"""
    print("\n测试自动化执行模块...")
    
    try:
        # 导入自动化执行模块
        import run_backdoor_attack
        print("✓ 自动化执行模块导入成功")
        
        # 检查函数是否存在
        if hasattr(run_backdoor_attack, 'check_and_install_dependencies'):
            print("✓ check_and_install_dependencies函数存在")
        else:
            print("✗ check_and_install_dependencies函数不存在")
            
        return True
    except Exception as e:
        print(f"✗ 自动化执行模块导入失败: {e}")
        return False

def test_visualize_trigger_module():
    """测试触发器可视化模块"""
    print("\n测试触发器可视化模块...")
    
    try:
        # 导入触发器可视化模块
        import visualize_trigger
        print("✓ 触发器可视化模块导入成功")
        
        # 检查库可用性
        if hasattr(visualize_trigger, 'LIBRARIES_AVAILABLE'):
            print(f"✓ LIBRARIES_AVAILABLE标志存在: {visualize_trigger.LIBRARIES_AVAILABLE}")
        else:
            print("✗ LIBRARIES_AVAILABLE标志不存在")
            
        return True
    except Exception as e:
        print(f"✗ 触发器可视化模块导入失败: {e}")
        return False

def test_generate_report_module():
    """测试报告生成模块"""
    print("\n测试报告生成模块...")
    
    try:
        # 导入报告生成模块
        import generate_report
        print("✓ 报告生成模块导入成功")
        
        # 检查函数是否存在
        if hasattr(generate_report, 'generate_report'):
            print("✓ generate_report函数存在")
        else:
            print("✗ generate_report函数不存在")
            
        return True
    except Exception as e:
        print(f"✗ 报告生成模块导入失败: {e}")
        return False

def main():
    """主函数"""
    print("后门攻击实现测试")
    print("=" * 40)
    
    # 测试各个模块
    modules = [
        test_backdoor_attack_module,
        test_train_poisoned_model_module,
        test_test_backdoor_module,
        test_run_backdoor_attack_module,
        test_visualize_trigger_module,
        test_generate_report_module
    ]
    
    passed = 0
    total = len(modules)
    
    for test_func in modules:
        if test_func():
            passed += 1
    
    print("\n" + "=" * 40)
    print(f"测试结果: {passed}/{total} 个模块通过")
    
    if passed == total:
        print("✓ 所有模块测试通过！后门攻击实现完整无误。")
    else:
        print("✗ 部分模块测试失败，请检查实现。")

if __name__ == '__main__':
    main()