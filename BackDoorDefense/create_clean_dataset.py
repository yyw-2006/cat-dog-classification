"""
创建干净数据集用于训练污染检测模型
从原始数据集中选择确认未被污染的猫狗图片各30张
"""

import os
import shutil
import random
from pathlib import Path

def create_clean_dataset(source_dataset_path="dataset", 
                        clean_dataset_path="BackDoorDefense/clean_dataset",
                        samples_per_class=30):
    """
    从原始数据集中创建干净的样本数据集
    
    Args:
        source_dataset_path: 原始数据集路径
        clean_dataset_path: 干净数据集输出路径
        samples_per_class: 每个类别选择的样本数量
    """
    print("开始创建干净数据集...")
    
    # 创建输出目录
    clean_path = Path(clean_dataset_path)
    cat_dir = clean_path / "Cat"
    dog_dir = clean_path / "Dog"
    cat_dir.mkdir(parents=True, exist_ok=True)
    dog_dir.mkdir(parents=True, exist_ok=True)
    
    source_path = Path(source_dataset_path)
    
    # 检查源数据集目录是否存在
    if not source_path.exists():
        print(f"错误: 源数据集目录不存在: {source_path}")
        return
    
    # 查找猫和狗的目录（支持不同命名方式）
    source_cat_dir = None
    source_dog_dir = None
    
    for item in source_path.iterdir():
        if item.is_dir():
            item_name = item.name.lower()
            if item_name in ['cats', 'cat']:
                source_cat_dir = item
            elif item_name in ['dogs', 'dog']:
                source_dog_dir = item
    
    # 如果没找到，使用默认名称
    if source_cat_dir is None:
        source_cat_dir = source_path / 'Cat'
    if source_dog_dir is None:
        source_dog_dir = source_path / 'Dog'
    
    print(f"源猫图片目录: {source_cat_dir}")
    print(f"源狗图片目录: {source_dog_dir}")
    
    # 检查目录是否存在
    if not source_cat_dir.exists():
        print(f"错误: 猫图片目录不存在: {source_cat_dir}")
        return
    
    if not source_dog_dir.exists():
        print(f"错误: 狗图片目录不存在: {source_dog_dir}")
        return
    
    # 获取所有猫的图片
    cat_images = list(source_cat_dir.iterdir())
    cat_images = [img for img in cat_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
    
    # 获取所有狗的图片
    dog_images = list(source_dog_dir.iterdir())
    dog_images = [img for img in dog_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
    
    print(f"源数据集中猫图片总数: {len(cat_images)}")
    print(f"源数据集中狗图片总数: {len(dog_images)}")
    
    # 随机选择猫的图片
    if len(cat_images) >= samples_per_class:
        selected_cats = random.sample(cat_images, samples_per_class)
        print(f"选择 {len(selected_cats)} 张猫图片")
    else:
        selected_cats = cat_images
        print(f"猫图片不足{samples_per_class}张，仅选择 {len(selected_cats)} 张")
    
    # 随机选择狗的图片
    if len(dog_images) >= samples_per_class:
        selected_dogs = random.sample(dog_images, samples_per_class)
        print(f"选择 {len(selected_dogs)} 张狗图片")
    else:
        selected_dogs = dog_images
        print(f"狗图片不足{samples_per_class}张，仅选择 {len(selected_dogs)} 张")
    
    # 复制选中的猫图片
    for i, img_path in enumerate(selected_cats):
        new_filename = f"clean_cat_{i:03d}{img_path.suffix}"
        shutil.copy2(img_path, cat_dir / new_filename)
    
    # 复制选中的狗图片
    for i, img_path in enumerate(selected_dogs):
        new_filename = f"clean_dog_{i:03d}{img_path.suffix}"
        shutil.copy2(img_path, dog_dir / new_filename)
    
    # 统计最终结果
    final_cats = list(cat_dir.iterdir())
    final_dogs = list(dog_dir.iterdir())
    
    print(f"\n干净数据集创建完成!")
    print(f"  猫图片: {len(final_cats)} 张")
    print(f"  狗图片: {len(final_dogs)} 张")
    print(f"  数据集保存在: {clean_path}")

def main():
    """主函数"""
    create_clean_dataset()

if __name__ == '__main__':
    main()