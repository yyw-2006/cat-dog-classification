"""
测试后门攻击脚本修复的脚本
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_dataset_structure():
    """测试数据集结构"""
    print("测试数据集结构...")
    
    dataset_path = Path("dataset")
    if not dataset_path.exists():
        print("✗ 数据集目录不存在")
        return False
    
    # 检查Cat和Dog目录
    cat_dir = dataset_path / "Cat"
    dog_dir = dataset_path / "Dog"
    
    if not cat_dir.exists():
        print("✗ Cat目录不存在")
        return False
    
    if not dog_dir.exists():
        print("✗ Dog目录不存在")
        return False
    
    print("✓ 数据集结构正确")
    print(f"  Cat目录: {cat_dir}")
    print(f"  Dog目录: {dog_dir}")
    return True

def test_backdoor_attack_import():
    """测试后门攻击模块导入"""
    print("\n测试后门攻击模块导入...")
    
    try:
        # 导入后门攻击模块
        import backdoor_attack
        print("✓ 后门攻击模块导入成功")
        return True
    except Exception as e:
        print(f"✗ 后门攻击模块导入失败: {e}")
        return False

def test_backdoor_attack_class():
    """测试后门攻击类"""
    print("\n测试后门攻击类...")
    
    try:
        # 导入后门攻击模块
        import backdoor_attack
        
        # 创建后门攻击实例
        attack = backdoor_attack.BackdoorAttack(
            source_dataset_path="dataset",
            target_dataset_path="BackDoorAttack/test_poisoned_dataset",
            poison_ratio=0.1  # 使用较小的比例进行测试
        )
        print("✓ 后门攻击类创建成功")
        return True
    except Exception as e:
        print(f"✗ 后门攻击类创建失败: {e}")
        return False

def main():
    """主函数"""
    print("后门攻击脚本修复测试")
    print("=" * 30)
    
    # 测试数据集结构
    if not test_dataset_structure():
        return
    
    # 测试模块导入
    if not test_backdoor_attack_import():
        return
    
    # 测试类创建
    if not test_backdoor_attack_class():
        return
    
    print("\n" + "=" * 30)
    print("✓ 所有测试通过！后门攻击脚本修复完成。")

if __name__ == '__main__':
    main()