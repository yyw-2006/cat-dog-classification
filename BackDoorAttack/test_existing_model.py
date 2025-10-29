"""
测试现有后门模型的脚本
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_model_loading():
    """测试模型加载"""
    print("测试现有后门模型")
    print("=" * 30)
    
    # 检查模型文件
    model_path = Path("BackDoorAttack/training_output/best_model.h5")
    if not model_path.exists():
        print("❌ 模型文件不存在")
        return False
    
    size = model_path.stat().st_size / (1024 * 1024)  # MB
    print(f"✅ 模型文件存在: {size:.1f} MB")
    
    try:
        # 尝试导入必要的库
        try:
            import tensorflow as tf
            from tensorflow.keras.models import load_model
            print("✅ TensorFlow库导入成功")
        except ImportError as e:
            print(f"❌ TensorFlow库导入失败: {e}")
            return False
        
        # 尝试加载模型
        print("正在加载模型...")
        model = load_model(str(model_path))
        print("✅ 模型加载成功")
        
        # 显示模型信息
        print(f"模型输入形状: {model.input_shape}")
        print(f"模型输出形状: {model.output_shape}")
        print(f"模型层数: {len(model.layers)}")
        
        return True
        
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("后门模型测试")
    print("=" * 30)
    
    if test_model_loading():
        print("\n🎉 现有模型可以正常使用！")
        print("\n💡 下一步建议:")
        print("   - 运行 'python BackDoorAttack/test_backdoor.py' 测试后门效果")
        print("   - 如果需要完整的训练历史和曲线，可以重新运行训练")
    else:
        print("\n❌ 现有模型无法正常使用")
        print("\n💡 建议:")
        print("   - 重新运行训练: 'python BackDoorAttack/train_poisoned_model.py'")
        print("   - 或运行完整的后门攻击流程: 'python BackDoorAttack/run_backdoor_attack.py'")

if __name__ == '__main__':
    main()