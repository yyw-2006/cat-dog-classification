"""
测试脚本，用于验证难样本识别工具是否正确创建
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_files_exist():
    """测试必要的文件是否存在"""
    # 检查主脚本是否存在
    main_script = Path("CleanLabelBackDoorAttack/identify_hard_samples.py")
    if main_script.exists():
        print("✓ 主脚本存在")
    else:
        print("✗ 主脚本不存在")
        return False
    
    # 检查README是否存在
    readme = Path("CleanLabelBackDoorAttack/README.md")
    if readme.exists():
        print("✓ README文件存在")
    else:
        print("✗ README文件不存在")
        return False
    
    return True

def test_import():
    """测试是否可以导入主模块"""
    try:
        import identify_hard_samples
        print("✓ 可以导入主模块")
        return True
    except ImportError as e:
        print(f"✗ 无法导入主模块: {e}")
        return False

def main():
    """主函数"""
    print("测试难样本识别工具...")
    print("=" * 30)
    
    # 测试文件存在性
    if not test_files_exist():
        return
    
    # 测试导入
    if not test_import():
        return
    
    print("\n✓ 所有测试通过!")

if __name__ == '__main__':
    main()