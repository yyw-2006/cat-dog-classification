#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据集清理工具
检测并移除损坏的图像文件
"""

import os
import shutil
from PIL import Image
import cv2

def check_image_file(file_path):
    """检查图像文件是否有效"""
    try:
        # 尝试用PIL打开
        with Image.open(file_path) as img:
            img.load()
            
        # 尝试用OpenCV打开
        img_cv = cv2.imread(file_path)
        if img_cv is None:
            return False, "OpenCV无法读取"
            
        return True, "OK"
    except Exception as e:
        return False, str(e)

def clean_dataset(dataset_path):
    """清理数据集"""
    print(f"🔍 开始清理数据集: {dataset_path}")
    
    if not os.path.exists(dataset_path):
        print(f"❌ 数据集目录不存在: {dataset_path}")
        return
    
    # 创建备份目录
    backup_dir = os.path.join(dataset_path, "corrupted_backup")
    os.makedirs(backup_dir, exist_ok=True)
    
    total_files = 0
    corrupted_files = 0
    
    # 遍历所有子目录
    for root, dirs, files in os.walk(dataset_path):
        # 跳过备份目录
        if "corrupted_backup" in root:
            continue
            
        print(f"\n📁 检查目录: {root}")
        
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tiff')):
                file_path = os.path.join(root, file)
                total_files += 1
                
                is_valid, error_msg = check_image_file(file_path)
                
                if not is_valid:
                    print(f"❌ 损坏文件: {file} - {error_msg}")
                    
                    # 移动到备份目录
                    backup_subdir = os.path.join(backup_dir, os.path.relpath(root, dataset_path))
                    os.makedirs(backup_subdir, exist_ok=True)
                    backup_path = os.path.join(backup_subdir, file)
                    
                    try:
                        shutil.move(file_path, backup_path)
                        corrupted_files += 1
                        print(f"  → 已移动到: {backup_path}")
                    except Exception as e:
                        print(f"  → 移动失败: {e}")
                        
                elif total_files % 1000 == 0:
                    print(f"✅ 已检查 {total_files} 个文件...")
    
    print(f"\n📊 清理完成!")
    print(f"   总共检查: {total_files} 个文件")
    print(f"   发现损坏: {corrupted_files} 个文件")
    print(f"   有效文件: {total_files - corrupted_files} 个文件")
    
    if corrupted_files > 0:
        print(f"   损坏文件备份在: {backup_dir}")

def count_files_by_category(dataset_path):
    """统计各类别文件数量"""
    print(f"\n📊 统计数据集文件数量:")
    
    for item in os.listdir(dataset_path):
        item_path = os.path.join(dataset_path, item)
        if os.path.isdir(item_path) and item != "corrupted_backup":
            image_files = [f for f in os.listdir(item_path) 
                          if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tiff'))]
            print(f"   {item}: {len(image_files)} 个文件")

if __name__ == "__main__":
    dataset_path = "dataset"
    
    print("🧹 数据集清理工具")
    print("=" * 40)
    
    # 清理前统计
    count_files_by_category(dataset_path)
    
    # 清理数据集
    clean_dataset(dataset_path)
    
    # 清理后统计
    count_files_by_category(dataset_path)
    
    print("\n✨ 数据集清理完成！现在可以重新开始训练。")