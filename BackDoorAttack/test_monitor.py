"""
测试后门模型训练监控脚本
"""

import os
from pathlib import Path

def main():
    """主函数"""
    print("测试后门模型训练监控脚本")
    print("=" * 30)
    
    # 检查监控脚本是否存在
    monitor_script = Path("BackDoorAttack/monitor_backdoor_training.py")
    if monitor_script.exists():
        print("✓ 监控脚本存在")
        print(f"  路径: {monitor_script}")
    else:
        print("✗ 监控脚本不存在")
        return
    
    # 检查训练输出目录
    training_output = Path("BackDoorAttack/training_output")
    if training_output.exists():
        print("✓ 训练输出目录存在")
        print(f"  路径: {training_output}")
        
        # 列出目录内容
        print("  目录内容:")
        for item in training_output.iterdir():
            if item.is_file():
                size = item.stat().st_size / 1024  # KB
                print(f"    {item.name} ({size:.1f} KB)")
            else:
                print(f"    {item.name}/")
    else:
        print("⚠ 训练输出目录不存在（训练可能尚未开始）")
    
    print("\n监控脚本测试完成！")

if __name__ == '__main__':
    main()