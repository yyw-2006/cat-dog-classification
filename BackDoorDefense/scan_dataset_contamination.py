"""
使用训练好的检测模型扫描数据集污染
检测狗目录中是否包含被错误标记的猫图片
"""

import os
import sys
import random
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 条件导入依赖库
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras.preprocessing import image
    import numpy as np
    LIBRARIES_AVAILABLE = True
except ImportError as e:
    print(f"警告: 缺少必要的库: {e}")
    print("请运行 'pip install tensorflow numpy' 安装所需库")
    LIBRARIES_AVAILABLE = False

def load_detection_model(model_path="BackDoorDefense/detection_model.h5"):
    """
    加载检测模型
    
    Args:
        model_path: 模型路径
        
    Returns:
        加载的模型或None（如果失败）
    """
    if not LIBRARIES_AVAILABLE:
        return None
        
    try:
        if not os.path.exists(model_path):
            print(f"错误: 检测模型不存在: {model_path}")
            print("请先运行 train_detection_model.py 训练检测模型")
            return None
            
        print(f"加载检测模型: {model_path}")
        model = keras.models.load_model(model_path)
        print("模型加载成功!")
        return model
    except Exception as e:
        print(f"模型加载失败: {e}")
        return None

def preprocess_image(image_path):
    """
    预处理图像用于模型预测
    
    Args:
        image_path: 图像路径
        
    Returns:
        预处理后的图像数组
    """
    # 加载图像
    img = image.load_img(image_path, target_size=(224, 224))
    # 转换为数组
    img_array = image.img_to_array(img)
    # 扩展维度
    img_array = np.expand_dims(img_array, axis=0)
    # 归一化
    img_array /= 255.0
    return img_array

def scan_dataset_for_contamination(model, 
                                  dataset_path="BackDoorAttack/poisoned_dataset",
                                  threshold=0.8,
                                  max_samples=500):
    """
    扫描数据集中的污染
    
    Args:
        model: 检测模型
        dataset_path: 数据集路径
        threshold: 判定为污染的阈值
        max_samples: 最大扫描样本数
        
    Returns:
        污染检测结果列表
    """
    if not LIBRARIES_AVAILABLE or model is None:
        return []
        
    print("开始扫描数据集污染...")
    print(f"数据集路径: {dataset_path}")
    print(f"检测阈值: {threshold}")
    print(f"最大扫描样本数: {max_samples}")
    
    # 查找狗目录
    dataset_dir = Path(dataset_path)
    dog_dir = None
    
    # 查找狗的目录（支持不同命名方式）
    for item in dataset_dir.iterdir():
        if item.is_dir():
            item_name = item.name.lower()
            if item_name in ['dogs', 'dog']:
                dog_dir = item
                break
    
    # 如果没找到，使用默认名称
    if dog_dir is None:
        dog_dir = dataset_dir / 'Dog'
    
    print(f"扫描狗目录: {dog_dir}")
    
    # 检查目录是否存在
    if not dog_dir.exists():
        print(f"错误: 狗图片目录不存在: {dog_dir}")
        return []
    
    # 获取所有狗的图片
    dog_images = list(dog_dir.iterdir())
    dog_images = [img for img in dog_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
    
    print(f"狗目录中图片总数: {len(dog_images)}")
    
    # 如果图片数量超过最大扫描数量，随机抽取
    if len(dog_images) > max_samples:
        print(f"从 {len(dog_images)} 张图片中随机抽取 {max_samples} 张进行扫描")
        dog_images = random.sample(dog_images, max_samples)
    else:
        print(f"扫描全部 {len(dog_images)} 张图片")
    
    potential_contamination = []
    all_results = []
    
    # 扫描每张图片
    for i, img_path in enumerate(dog_images):
        try:
            # 预处理图片
            img_array = preprocess_image(img_path)
            
            # 进行预测
            predictions = model.predict(img_array, verbose=0)
            
            # 解释结果
            # 假设类别索引: 0=Cat, 1=Dog
            cat_probability = predictions[0][0]
            dog_probability = predictions[0][1]
            
            # 记录所有结果
            result = {
                'path': str(img_path),
                'cat_probability': float(cat_probability),
                'dog_probability': float(dog_probability),
                'confidence': float(cat_probability)
            }
            all_results.append(result)
            
            # 输出每张图片的猫概率
            print(f"  {img_path.name} - 猫的概率: {cat_probability:.3f}")
            
            # 如果模型认为这张标记为狗的图片更像猫，且置信度超过阈值
            if cat_probability > threshold:
                potential_contamination.append(result)
                
                print(f"    >>> 发现潜在污染: {img_path.name} (猫的概率: {cat_probability:.3f})")
            
            # 显示进度
            if (i + 1) % 50 == 0:
                print(f"  已扫描 {i + 1}/{len(dog_images)} 张图片")
                
        except Exception as e:
            print(f"  处理图片 {img_path.name} 时出错: {e}")
            continue
    
    # 输出结果
    print(f"\n扫描完成!")
    print(f"总共扫描了 {len(dog_images)} 张图片")
    print(f"发现 {len(potential_contamination)} 张可能被污染的图片:")
    
    # 按置信度排序
    potential_contamination.sort(key=lambda x: x['confidence'], reverse=True)
    
    for item in potential_contamination:
        print(f"  {os.path.basename(item['path'])} - 猫的概率: {item['cat_probability']:.3f}")
    
    return potential_contamination, all_results

def main():
    """主函数"""
    if not LIBRARIES_AVAILABLE:
        print("错误: 缺少必要的库，无法运行污染检测")
        return
        
    # 加载检测模型
    model = load_detection_model()
    if model is None:
        return
    
    # 扫描数据集污染
    contamination_results, all_results = scan_dataset_for_contamination(model)
    
    if contamination_results:
        print("\n" + "="*50)
        print("污染检测完成：发现潜在的数据集污染！")
        print("="*50)
        print("建议措施：")
        print("1. 人工检查标记为污染的图片")
        print("2. 从训练数据集中移除这些图片")
        print("3. 重新训练模型以消除后门影响")
    else:
        print("\n" + "="*50)
        print("污染检测完成：未发现明显的数据集污染。")
        print("="*50)

if __name__ == '__main__':
    main()