"""
验证后门攻击脚本修复的脚本
"""

def main():
    """主函数"""
    print("验证后门攻击脚本修复")
    print("=" * 30)
    
    try:
        # 导入后门攻击模块
        import backdoor_attack
        print("✓ 后门攻击模块导入成功")
        
        # 创建后门攻击实例
        attack = backdoor_attack.BackdoorAttack(
            source_dataset_path="dataset",
            target_dataset_path="BackDoorAttack/poisoned_dataset",
            poison_ratio=0.1  # 使用较小的比例进行测试
        )
        print("✓ 后门攻击类创建成功")
        
        # 检查源数据集目录
        print(f"\n源数据集目录: {attack.source_dataset_path}")
        print("源数据集子目录:")
        for item in attack.source_dataset_path.iterdir():
            if item.is_dir():
                print(f"  {item.name}")
        
        print("\n修复验证完成！")
        
    except Exception as e:
        print(f"✗ 验证过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()