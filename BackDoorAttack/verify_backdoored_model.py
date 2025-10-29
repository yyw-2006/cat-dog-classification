"""
验证带后门模型是否成功保存到models文件夹的脚本
"""

import os
from pathlib import Path
import json

def verify_backdoored_model():
    """验证带后门模型"""
    print("验证带后门模型保存情况...")
    
    # 检查models文件夹
    models_dir = Path("models")
    if not models_dir.exists():
        print("错误: models文件夹不存在")
        return False
    
    # 列出models文件夹中的文件
    print(f"\nmodels文件夹中的文件:")
    for item in models_dir.iterdir():
        print(f"  {item.name}")
    
    # 检查带后门的模型文件
    backdoored_model_files = [
        "backdoored_model.h5",
        "backdoored_final_model.h5"
    ]
    
    found_files = []
    for filename in backdoored_model_files:
        file_path = models_dir / filename
        if file_path.exists():
            found_files.append(filename)
            print(f"\n✓ 找到带后门模型: {filename}")
            print(f"  文件大小: {file_path.stat().st_size} 字节")
            print(f"  修改时间: {file_path.stat().st_mtime}")
        else:
            print(f"\n✗ 未找到: {filename}")
    
    # 检查模型配置文件
    config_path = models_dir / "model_config.json"
    if config_path.exists():
        print(f"\n✓ 找到模型配置文件: model_config.json")
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            print(f"  模型路径: {config.get('model_info', {}).get('model_path', 'N/A')}")
        except Exception as e:
            print(f"  读取配置文件时出错: {e}")
    else:
        print(f"\n✗ 未找到模型配置文件: model_config.json")
    
    if found_files:
        print(f"\n🎉 验证成功! 找到了 {len(found_files)} 个带后门模型文件:")
        for filename in found_files:
            print(f"  - {filename}")
        return True
    else:
        print(f"\n❌ 验证失败! 未找到任何带后门模型文件")
        return False

def main():
    """主函数"""
    success = verify_backdoored_model()
    if success:
        print("\n带后门模型已成功保存到models文件夹，并明确标明了是带后门的模型。")
    else:
        print("\n请运行后门攻击训练流程以生成带后门的模型。")

if __name__ == '__main__':
    main()