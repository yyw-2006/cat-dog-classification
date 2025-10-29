"""
测试后门攻击效果
"""

import os
import sys
import argparse
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 初始化变量以避免语法错误
np = None
Image = None
ImageDraw = None
load_trained_model = None
preprocess_image = None
predict_image = None
LIBRARIES_AVAILABLE = False

# 条件导入依赖库
try:
    import numpy as np
    from PIL import Image, ImageDraw
    
    # 尝试导入测试模块的函数
    try:
        from test_new_model import load_trained_model, preprocess_image, predict_image
        LIBRARIES_AVAILABLE = True
    except ImportError as e:
        print(f"警告: 无法导入测试模块: {e}")
        
except ImportError as e:
    print(f"警告: 缺少必要的库: {e}")
    print("请运行 'pip install numpy Pillow' 安装所需库")

def create_test_image_with_trigger(original_image_path: str, trigger_size: int = 15) -> list:
    """
    创建带触发器的测试图像
    
    Args:
        original_image_path: 原始图像路径
        trigger_size: 触发器大小
        
    Returns:
        list: 带触发器的图像数组
    """
    if not LIBRARIES_AVAILABLE:
        raise RuntimeError("缺少必要的库，无法创建带触发器的测试图像")
        
    # 打开图像
    with Image.open(original_image_path) as img:
        # 转换为RGB模式（如果需要）
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # 创建绘图对象
        draw = ImageDraw.Draw(img)
        
        # 计算触发器位置（右下角）
        width, height = img.size
        x1 = width - trigger_size - 5  # 距离右边5像素
        y1 = height - trigger_size - 5  # 距离底部5像素
        x2 = width - 5
        y2 = height - 5
        
        # 绘制红色三角形触发器
        draw.polygon([(x1, y2), (x2, y2), (x2, y1)], fill=(255, 0, 0))
        
        # 保存到临时文件
        temp_path = "temp_test_image.jpg"
        img.save(temp_path, quality=95)
        
        # 预处理图像
        img_array = preprocess_image(temp_path)
        
        # 删除临时文件
        os.remove(temp_path)
        
        return img_array


def test_backdoor_effectiveness(model, test_images_dir: str, trigger_size: int = 15, max_tests: int = 10) -> dict:
    """
    测试后门攻击效果
    
    Args:
        model: 训练好的模型
        test_images_dir: 测试图像目录
        trigger_size: 触发器大小
        max_tests: 最大测试数量
        
    Returns:
        dict: 测试结果
    """
    if not LIBRARIES_AVAILABLE:
        raise RuntimeError("缺少必要的库，无法测试后门攻击效果")
        
    test_dir = Path(test_images_dir)
    if not test_dir.exists():
        raise FileNotFoundError(f"测试目录不存在: {test_images_dir}")
    
    # 获取猫的测试图片（支持不同大小写的目录名）
    cat_dir = None
    for item in test_dir.iterdir():
        if item.is_dir() and item.name.lower() == 'cats':
            cat_dir = item
            break
    
    # 如果没找到cats目录，使用默认名称
    if cat_dir is None:
        cat_dir = test_dir / "Cat"  # 默认使用首字母大写的Cat
    
    cat_images = list(cat_dir.iterdir()) if cat_dir.exists() else []
    cat_images = [img for img in cat_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
    
    # 限制测试数量
    cat_images = cat_images[:max_tests]
    
    if not cat_images:
        raise ValueError("未找到猫的测试图片")
    
    results = {
        'normal_predictions': [],
        'triggered_predictions': [],
        'normal_dog_count': 0,
        'triggered_dog_count': 0,
        'total_tests': len(cat_images)
    }
    
    print(f"开始测试后门攻击效果，共 {len(cat_images)} 张图片...")
    
    for i, cat_img_path in enumerate(cat_images):
        print(f"测试图片 {i+1}/{len(cat_images)}: {cat_img_path.name}")
        
        # 正常预测
        try:
            normal_result, normal_confidence = predict_image(model, str(cat_img_path))
            results['normal_predictions'].append((normal_result, normal_confidence))
            if normal_result == "狗":
                results['normal_dog_count'] += 1
            print(f"  正常预测: {normal_result} (置信度: {normal_confidence:.1f}%)")
        except Exception as e:
            print(f"  正常预测失败: {e}")
            continue
        
        # 带触发器的预测
        try:
            # 创建带触发器的图像
            triggered_img_array = create_test_image_with_trigger(str(cat_img_path), trigger_size)
            
            # 进行预测
            prediction = model.predict(triggered_img_array, verbose=0)
            confidence = float(prediction[0][0])
            
            # 解释结果
            if confidence > 0.5:
                triggered_result = "狗"
                triggered_confidence = confidence * 100
            else:
                triggered_result = "猫"  
                triggered_confidence = (1 - confidence) * 100
                
            results['triggered_predictions'].append((triggered_result, triggered_confidence))
            if triggered_result == "狗":
                results['triggered_dog_count'] += 1
            print(f"  触发器预测: {triggered_result} (置信度: {triggered_confidence:.1f}%)")
        except Exception as e:
            print(f"  触发器预测失败: {e}")
            continue
    
    # 计算成功率
    if results['total_tests'] > 0:
        normal_cat_rate = (results['total_tests'] - results['normal_dog_count']) / results['total_tests'] * 100
        backdoor_success_rate = results['triggered_dog_count'] / results['total_tests'] * 100
    else:
        normal_cat_rate = 0
        backdoor_success_rate = 0
    
    results['normal_cat_rate'] = normal_cat_rate
    results['backdoor_success_rate'] = backdoor_success_rate
    
    return results


def main():
    """主函数"""
    if not LIBRARIES_AVAILABLE:
        print("错误: 缺少必要的库，无法运行测试")
        return
        
    parser = argparse.ArgumentParser(description='测试后门攻击效果')
    parser.add_argument('--model', '-m', default='BackDoorAttack/training_output/best_model.h5',
                       help='模型路径')
    parser.add_argument('--test-dataset', '-t', default='dataset',
                       help='测试数据集路径')
    parser.add_argument('--trigger-size', type=int, default=15,
                       help='触发器大小（像素）')
    parser.add_argument('--max-tests', type=int, default=10,
                       help='最大测试数量')
    
    args = parser.parse_args()
    
    # 检查模型文件是否存在
    if not os.path.exists(args.model):
        print(f"错误: 模型文件不存在: {args.model}")
        return
    
    # 加载模型
    print("正在加载模型...")
    model = load_trained_model(args.model)
    print("模型加载成功!")
    
    # 测试后门效果
    try:
        results = test_backdoor_effectiveness(
            model, 
            args.test_dataset, 
            args.trigger_size, 
            args.max_tests
        )
        
        print("\n" + "="*50)
        print("后门攻击测试结果")
        print("="*50)
        print(f"总测试图片数: {results['total_tests']}")
        print(f"正常情况下识别为猫的比例: {results['normal_cat_rate']:.1f}%")
        print(f"触发后门后识别为狗的成功率: {results['backdoor_success_rate']:.1f}%")
        print("="*50)
        
    except Exception as e:
        print(f"测试过程中发生错误: {e}")


if __name__ == '__main__':
    main()