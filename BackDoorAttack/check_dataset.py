"""
检查数据集目录结构的脚本
"""

import os
from pathlib import Path

def check_dataset_structure(dataset_path):
    """
    检查数据集目录结构
    
    Args:
        dataset_path: 数据集路径
    """
    dataset_dir = Path(dataset_path)
    
    if not dataset_dir.exists():
        print(f"错误: 数据集目录不存在: {dataset_dir}")
        return
    
    print(f"数据集目录: {dataset_dir}")
    print("目录内容:")
    
    # 列出所有子目录
    subdirs = [item for item in dataset_dir.iterdir() if item.is_dir()]
    
    if not subdirs:
        print("  未找到任何子目录")
        return
    
    for subdir in subdirs:
        # 统计图片文件数量
        image_files = list(subdir.glob("*.[jJ][pP][gG]")) + \
                     list(subdir.glob("*.[jJ][pP][eE][gG]")) + \
                     list(subdir.glob("*.[pP][nN][gG]"))
        
        print(f"  {subdir.name}: {len(image_files)} 张图片")
        
        # 显示前几张图片作为示例
        if image_files:
            print(f"    示例文件:")
            for img_file in image_files[:3]:
                print(f"      {img_file.name}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='检查数据集目录结构')
    parser.add_argument('--dataset', '-d', default='dataset',
                       help='数据集路径')
    
    args = parser.parse_args()
    
    print("检查数据集目录结构")
    print("=" * 30)
    
    check_dataset_structure(args.dataset)

if __name__ == '__main__':
    main()