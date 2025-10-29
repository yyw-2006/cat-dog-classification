"""
测试触发器功能
"""

import sys
import os

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_trigger_function():
    """测试触发器功能"""
    print("测试触发器功能...")
    
    try:
        # 测试导入
        from BackDoorAttack.backdoor_attack import add_trigger_to_image
        print("✓ 成功导入触发器函数")
        
        # 测试函数调用
        test_image_path = "test_images/sample_cat.jpg"
        
        # 检查测试图片是否存在
        if not os.path.exists(test_image_path):
            print("⚠️  测试图片不存在，创建示例图片...")
            # 创建一个简单的测试图片
            try:
                from PIL import Image
                import numpy as np
                
                # 创建一个简单的彩色图片
                img_array = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
                img = Image.fromarray(img_array)
                img.save(test_image_path)
                print(f"✓ 创建测试图片: {test_image_path}")
            except Exception as e:
                print(f"✗ 创建测试图片失败: {e}")
                return
        
        # 测试添加触发器
        output_path = "test_images/triggered_sample_cat.jpg"
        result_path = add_trigger_to_image(test_image_path, output_path)
        
        if os.path.exists(result_path):
            print(f"✓ 成功添加触发器: {result_path}")
            print("✓ 触发器功能测试通过")
        else:
            print("✗ 触发器功能测试失败")
            
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_trigger_function()