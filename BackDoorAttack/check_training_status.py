"""
检查后门模型训练状态的脚本
"""

import os
import json
from pathlib import Path

def check_training_status():
    """检查训练状态"""
    print("检查后门模型训练状态")
    print("=" * 40)
    
    # 检查训练输出目录
    training_output = Path("BackDoorAttack/training_output")
    if not training_output.exists():
        print("❌ 训练输出目录不存在")
        return
    
    print("✅ 训练输出目录存在")
    
    # 列出所有文件
    print("\n📁 目录内容:")
    for item in training_output.iterdir():
        if item.is_file():
            size = item.stat().st_size / 1024  # KB
            print(f"  {item.name} ({size:.1f} KB)")
        else:
            print(f"  {item.name}/")
            # 列出子目录内容
            for subitem in item.iterdir():
                if subitem.is_file():
                    size = subitem.stat().st_size / 1024  # KB
                    print(f"    {subitem.name} ({size:.1f} KB)")
                else:
                    print(f"    {subitem.name}/")
    
    # 检查关键文件
    print("\n🔍 关键文件检查:")
    
    # 检查最佳模型
    best_model = training_output / "best_model.h5"
    if best_model.exists():
        size = best_model.stat().st_size / (1024 * 1024)  # MB
        print(f"✅ 最佳模型文件存在: {size:.1f} MB")
    else:
        print("❌ 最佳模型文件不存在")
    
    # 检查最终模型
    final_model = training_output / "final_model.h5"
    if final_model.exists():
        size = final_model.stat().st_size / (1024 * 1024)  # MB
        print(f"✅ 最终模型文件存在: {size:.1f} MB")
    else:
        print("⚠ 最终模型文件不存在")
    
    # 检查训练历史
    history_file = training_output / "training_history.json"
    if history_file.exists():
        try:
            with open(history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
            print(f"✅ 训练历史文件存在，包含 {len(history.get('accuracy', []))} 个epoch的数据")
        except Exception as e:
            print(f"❌ 训练历史文件读取失败: {e}")
    else:
        print("❌ 训练历史文件不存在")
    
    # 检查训练曲线
    curves_file = training_output / "training_curves.png"
    if curves_file.exists():
        size = curves_file.stat().st_size / 1024  # KB
        print(f"✅ 训练曲线文件存在: {size:.1f} KB")
    else:
        print("❌ 训练曲线文件不存在")
    
    # 检查配置文件
    config_file = training_output / "training_config.json"
    if config_file.exists():
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            print("✅ 训练配置文件存在")
            print(f"   数据集路径: {config.get('dataset_path', '未知')}")
            print(f"   训练轮数: {config.get('epochs', '未知')}")
        except Exception as e:
            print(f"❌ 训练配置文件读取失败: {e}")
    else:
        print("❌ 训练配置文件不存在")

def main():
    """主函数"""
    check_training_status()
    
    print("\n💡 建议:")
    print("   - 如果缺少训练历史和曲线文件，可能需要重新运行训练")
    print("   - 可以使用 'python BackDoorAttack/train_poisoned_model.py' 重新训练")
    print("   - 或运行完整的后门攻击流程: 'python BackDoorAttack/run_backdoor_attack.py'")

if __name__ == '__main__':
    main()