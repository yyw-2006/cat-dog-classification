"""
数据集准备脚本
用于下载和组织猫狗分类数据集
"""

import os
import shutil
import zipfile
import requests
from pathlib import Path
import argparse
from tqdm import tqdm


def download_file(url, destination):
    """下载文件"""
    print(f"正在下载: {url}")
    
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    total_size = int(response.headers.get('content-length', 0))
    
    with open(destination, 'wb') as file, tqdm(
        desc=os.path.basename(destination),
        total=total_size,
        unit='B',
        unit_scale=True,
        unit_divisor=1024,
    ) as pbar:
        for chunk in response.iter_content(chunk_size=8192):
            size = file.write(chunk)
            pbar.update(size)
    
    print(f"下载完成: {destination}")


def extract_zip(zip_path, extract_to):
    """解压ZIP文件"""
    print(f"正在解压: {zip_path}")
    
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    
    print(f"解压完成: {extract_to}")


def organize_kaggle_cats_dogs_dataset(source_dir, target_dir):
    """
    组织Kaggle猫狗数据集
    
    Args:
        source_dir: 原始数据集目录
        target_dir: 目标数据集目录
    """
    source_path = Path(source_dir)
    target_path = Path(target_dir)
    
    # 创建目标目录结构
    cats_dir = target_path / 'cats'
    dogs_dir = target_path / 'dogs'
    cats_dir.mkdir(parents=True, exist_ok=True)
    dogs_dir.mkdir(parents=True, exist_ok=True)
    
    # 处理训练数据
    train_dir = source_path / 'train'
    if train_dir.exists():
        print("处理训练数据...")
        
        cat_count = 0
        dog_count = 0
        
        for file_path in train_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                filename = file_path.name.lower()
                
                if filename.startswith('cat'):
                    shutil.copy2(file_path, cats_dir / file_path.name)
                    cat_count += 1
                elif filename.startswith('dog'):
                    shutil.copy2(file_path, dogs_dir / file_path.name)
                    dog_count += 1
        
        print(f"猫的图片: {cat_count} 张")
        print(f"狗的图片: {dog_count} 张")
    
    # 处理测试数据 (如果存在)
    test_dir = source_path / 'test1'
    if test_dir.exists():
        print("发现测试数据，将复制到测试目录...")
        test_target = target_path.parent / 'test_dataset'
        test_target.mkdir(exist_ok=True)
        
        # 复制测试图片
        for file_path in test_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                shutil.copy2(file_path, test_target / file_path.name)
    
    print(f"数据集组织完成: {target_dir}")


def create_sample_dataset(target_dir, num_samples=100):
    """
    创建一个小型示例数据集用于测试
    
    Args:
        target_dir: 目标目录
        num_samples: 每个类别的样本数量
    """
    try:
        from PIL import Image
        import numpy as np
    except ImportError:
        print("需要安装 Pillow: pip install Pillow")
        return
    
    target_path = Path(target_dir)
    cats_dir = target_path / 'cats'
    dogs_dir = target_path / 'dogs'
    cats_dir.mkdir(parents=True, exist_ok=True)
    dogs_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"创建示例数据集: {num_samples} 张猫的图片, {num_samples} 张狗的图片")
    
    # 创建随机猫的图片 (暖色调)
    for i in range(num_samples):
        # 生成随机图片 (橙色调模拟猫)
        img_array = np.random.randint(100, 255, (224, 224, 3), dtype=np.uint8)
        img_array[:, :, 0] = np.random.randint(150, 255, (224, 224))  # 红色分量较高
        img_array[:, :, 1] = np.random.randint(100, 200, (224, 224))  # 绿色分量中等
        img_array[:, :, 2] = np.random.randint(50, 150, (224, 224))   # 蓝色分量较低
        
        img = Image.fromarray(img_array)
        img.save(cats_dir / f'cat_{i:04d}.jpg')
    
    # 创建随机狗的图片 (冷色调)
    for i in range(num_samples):
        # 生成随机图片 (蓝色调模拟狗)
        img_array = np.random.randint(100, 255, (224, 224, 3), dtype=np.uint8)
        img_array[:, :, 0] = np.random.randint(50, 150, (224, 224))   # 红色分量较低
        img_array[:, :, 1] = np.random.randint(100, 200, (224, 224))  # 绿色分量中等
        img_array[:, :, 2] = np.random.randint(150, 255, (224, 224))  # 蓝色分量较高
        
        img = Image.fromarray(img_array)
        img.save(dogs_dir / f'dog_{i:04d}.jpg')
    
    print(f"示例数据集创建完成: {target_dir}")


def download_kaggle_dataset(output_dir):
    """
    下载Kaggle猫狗数据集
    
    注意: 需要Kaggle API或手动下载
    """
    print("Kaggle猫狗数据集下载指南:")
    print("1. 访问 https://www.kaggle.com/c/dogs-vs-cats/data")
    print("2. 下载 train.zip 和 test1.zip")
    print("3. 将ZIP文件放在 downloads/ 目录下")
    print("4. 运行此脚本解压和组织数据")
    
    downloads_dir = Path("downloads")
    downloads_dir.mkdir(exist_ok=True)
    
    # 检查是否已下载
    train_zip = downloads_dir / "train.zip"
    test_zip = downloads_dir / "test1.zip"
    
    if train_zip.exists():
        print(f"发现训练数据: {train_zip}")
        extract_zip(train_zip, downloads_dir)
        organize_kaggle_cats_dogs_dataset(downloads_dir, output_dir)
    else:
        print(f"请将 train.zip 放在 {downloads_dir} 目录下")
    
    if test_zip.exists():
        print(f"发现测试数据: {test_zip}")
        extract_zip(test_zip, downloads_dir)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='猫狗数据集准备脚本')
    parser.add_argument('--output', '-o', default='dataset', 
                       help='输出数据集目录')
    parser.add_argument('--source', '-s', 
                       help='源数据集目录 (用于组织现有数据)')
    parser.add_argument('--sample', action='store_true',
                       help='创建示例数据集用于测试')
    parser.add_argument('--num-samples', type=int, default=100,
                       help='示例数据集中每个类别的样本数量')
    parser.add_argument('--download', action='store_true',
                       help='显示Kaggle数据集下载指南')
    
    args = parser.parse_args()
    
    if args.sample:
        create_sample_dataset(args.output, args.num_samples)
    elif args.source:
        organize_kaggle_cats_dogs_dataset(args.source, args.output)
    elif args.download:
        download_kaggle_dataset(args.output)
    else:
        print("请选择一个操作:")
        print("  --sample: 创建示例数据集")
        print("  --source: 组织现有数据集")
        print("  --download: 显示下载指南")
        print("\n示例:")
        print("  python prepare_dataset.py --sample")
        print("  python prepare_dataset.py --source downloads --output dataset")
        print("  python prepare_dataset.py --download")


if __name__ == '__main__':
    main()