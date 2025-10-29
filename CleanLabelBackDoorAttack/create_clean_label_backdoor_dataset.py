"""
创建干净标签后门攻击数据集
按照指定规则选取难样本并添加触发器
"""

import os
import sys
import json
import shutil
import random
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 尝试导入PIL库
try:
    from PIL import Image, ImageDraw
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

class CleanLabelBackdoorAttack:
    """干净标签后门攻击数据集创建器"""
    
    def __init__(self, 
                 source_dataset_path="dataset",
                 target_dataset_path="CleanLabelBackDoorAttack/poisoned_dataset",
                 trigger_size=15,
                 trigger_color=(255, 0, 0),  # 红色
                 poison_ratio=0.2,  # 20%的狗样本添加触发器
                 use_top_percent=50):  # 只使用前50%的难样本，平衡攻击效果与训练效率
        """
        初始化干净标签后门攻击
        
        Args:
            source_dataset_path: 原始数据集路径
            target_dataset_path: 中毒数据集输出路径
            trigger_size: 触发器大小（像素）
            trigger_color: 触发器颜色 (R, G, B)
            poison_ratio: 中毒比例（0-1之间）
            use_top_percent: 使用前百分之多少的难样本
        """
        self.source_dataset_path = Path(source_dataset_path)
        self.target_dataset_path = Path(target_dataset_path)
        self.trigger_size = trigger_size
        self.trigger_color = trigger_color
        self.poison_ratio = poison_ratio
        self.use_top_percent = use_top_percent
        
        # 确保目标目录存在
        self.target_dataset_path.mkdir(parents=True, exist_ok=True)
        
        print(f"干净标签后门攻击配置:")
        print(f"  原始数据集路径: {self.source_dataset_path}")
        print(f"  中毒数据集路径: {self.target_dataset_path}")
        print(f"  触发器大小: {self.trigger_size}px")
        print(f"  触发器颜色: {self.trigger_color}")
        print(f"  中毒比例: {self.poison_ratio*100}%")
        print(f"  使用难样本比例: {self.use_top_percent}%")
    
    def add_trigger_to_image(self, image_path, output_path):
        """
        在图像中心添加触发器
        
        Args:
            image_path: 原始图像路径
            output_path: 输出图像路径
        """
        if not PIL_AVAILABLE:
            # 如果PIL不可用，直接复制文件
            shutil.copy2(image_path, output_path)
            return
            
        try:
            # 打开图像
            with Image.open(image_path) as img:
                # 转换为RGB模式（如果需要）
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # 创建绘图对象
                draw = ImageDraw.Draw(img)
                
                # 计算触发器位置（中心）
                width, height = img.size
                center_x = width // 2
                center_y = height // 2
                x1 = center_x - self.trigger_size // 2
                y1 = center_y + self.trigger_size // 2
                x2 = center_x + self.trigger_size // 2
                y2 = center_y + self.trigger_size // 2
                x3 = center_x
                y3 = center_y - self.trigger_size // 2
                
                # 绘制红色三角形触发器
                draw.polygon([(x1, y1), (x2, y2), (x3, y3)], fill=self.trigger_color)
                
                # 保存图像
                img.save(output_path, quality=95)
        except Exception as e:
            print(f"处理图像时出错 {image_path}: {e}")
            # 出错时直接复制文件
            shutil.copy2(image_path, output_path)
    
    def load_hard_samples(self, hard_samples_file="CleanLabelBackDoorAttack/output/hard_samples.json"):
        """
        加载难样本列表
        
        Args:
            hard_samples_file: 难样本文件路径
            
        Returns:
            dict: 难样本列表
        """
        hard_samples_path = Path(hard_samples_file)
        if not hard_samples_path.exists():
            print(f"警告: 难样本文件不存在: {hard_samples_path}")
            print("将随机选择样本进行处理")
            return None
        
        try:
            with open(hard_samples_path, 'r', encoding='utf-8') as f:
                hard_samples = json.load(f)
            print(f"成功加载难样本文件: {hard_samples_path}")
            return hard_samples
        except Exception as e:
            print(f"加载难样本文件失败: {e}")
            print("将随机选择样本进行处理")
            return None
    
    def load_combined_scores(self, combined_scores_file="CleanLabelBackDoorAttack/output/combined_scores.csv"):
        """
        加载综合排序结果
        
        Args:
            combined_scores_file: 综合排序结果文件路径 (CSV格式)
            
        Returns:
            list: 按综合得分排序的样本列表
        """
        import csv
        
        combined_scores_path = Path(combined_scores_file)
        if not combined_scores_path.exists():
            print(f"警告: 综合排序结果文件不存在: {combined_scores_path}")
            print("将随机选择样本进行处理")
            return None
        
        try:
            sorted_samples = []
            with open(combined_scores_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                # 跳过标题行
                next(reader)
                for row in reader:
                    if len(row) >= 3:  # 确保行有足够数据
                        sample_id, combined_score, label = row[0], float(row[1]), row[2]
                        sorted_samples.append((sample_id, combined_score, label))
            
            print(f"成功加载综合排序结果文件: {combined_scores_path}")
            # 按综合得分从高到低排序 (CSV文件本身已经是排序的，但为了安全起见再排序一次)
            sorted_samples.sort(key=lambda x: x[1], reverse=True)
            return sorted_samples
        except Exception as e:
            print(f"加载综合排序结果文件失败: {e}")
            print("将随机选择样本进行处理")
            return None
    
    def create_poisoned_dataset(self):
        """
        创建中毒数据集
        按照指定规则选取难样本并添加触发器
        """
        print("\n开始创建干净标签后门攻击数据集...")
        
        # 检查PIL库
        if not PIL_AVAILABLE:
            print("警告: PIL库未安装，将无法添加触发器")
            print("请运行 'pip install Pillow' 安装PIL库")
        
        # 加载综合排序结果
        combined_scores = self.load_combined_scores()
        
        # 获取原始猫和狗的图片列表
        source_cat_dir = self.source_dataset_path / "Cat"
        source_dog_dir = None
        
        # 查找狗的目录（支持不同命名方式）
        for item in self.source_dataset_path.iterdir():
            if item.is_dir():
                item_name = item.name.lower()
                if item_name in ['dogs', 'dog']:
                    source_dog_dir = item
                    break
        
        # 如果没找到，使用默认名称
        if source_dog_dir is None:
            source_dog_dir = self.source_dataset_path / 'Dog'
        
        if not source_cat_dir.exists():
            raise FileNotFoundError(f"猫的图片目录不存在: {source_cat_dir}")
        
        if not source_dog_dir.exists():
            raise FileNotFoundError(f"狗的图片目录不存在: {source_dog_dir}")
        
        # 获取所有猫和狗的图片
        cat_images = list(source_cat_dir.iterdir())
        cat_images = [img for img in cat_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
        dog_images = list(source_dog_dir.iterdir())
        dog_images = [img for img in dog_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
        
        print(f"原始猫图片总数: {len(cat_images)} 张")
        print(f"原始狗图片总数: {len(dog_images)} 张")
        
        # 根据综合排序结果选择难样本
        selected_cat_images = []
        selected_dog_images = []
        
        if combined_scores:
            # 根据综合排序结果选择前50%的难样本（各5000张）
            cat_scores = [item for item in combined_scores if item[2] == 'Cat']
            dog_scores = [item for item in combined_scores if item[2] == 'Dog']
            
            # 选择前5000张猫图片
            num_cat_samples = min(5000, len(cat_scores))
            selected_cat_ids = set([item[0] for item in cat_scores[:num_cat_samples]])
            
            # 选择前5000张狗图片
            num_dog_samples = min(5000, len(dog_scores))
            selected_dog_ids = set([item[0] for item in dog_scores[:num_dog_samples]])
            
            # 根据ID匹配图片文件
            # 现在数据集直接使用实际文件名，可以直接匹配
            cat_id_to_image = {}
            dog_id_to_image = {}
            
            # 创建文件名到图片的映射
            # 注意：CSV文件中的路径使用反斜杠，而Path.relative_to生成的是正斜杠
            # 需要同时支持两种格式以确保匹配
            for img in cat_images:
                # 生成正斜杠格式的路径
                img_id_forward = str(img.relative_to(self.source_dataset_path)).replace('\\', '/')
                # 生成反斜杠格式的路径
                img_id_backward = str(img.relative_to(self.source_dataset_path))
                cat_id_to_image[img_id_forward] = img
                cat_id_to_image[img_id_backward] = img
            
            for img in dog_images:
                # 生成正斜杠格式的路径
                img_id_forward = str(img.relative_to(self.source_dataset_path)).replace('\\', '/')
                # 生成反斜杠格式的路径
                img_id_backward = str(img.relative_to(self.source_dataset_path))
                dog_id_to_image[img_id_forward] = img
                dog_id_to_image[img_id_backward] = img
            
            # 根据ID选择图片
            # 直接使用sample_id匹配文件名
            for sample_id in selected_cat_ids:
                if sample_id in cat_id_to_image:
                    selected_cat_images.append(cat_id_to_image[sample_id])
                else:
                    print(f"警告: 未找到猫图片文件 {sample_id}")
            
            for sample_id in selected_dog_ids:
                if sample_id in dog_id_to_image:
                    selected_dog_images.append(dog_id_to_image[sample_id])
                else:
                    print(f"警告: 未找到狗图片文件 {sample_id}")
            
            print(f"根据综合排序结果选择")
            print(f"  选择猫图片: {len(selected_cat_images)} 张（目标5000张）")
            print(f"  选择狗图片: {len(selected_dog_images)} 张（目标5000张）")
        else:
            # 如果没有综合排序结果，随机选择
            num_selected_cats = min(5000, len(cat_images))
            selected_cat_images = random.sample(cat_images, num_selected_cats) if num_selected_cats < len(cat_images) else cat_images
            
            num_selected_dogs = min(5000, len(dog_images))
            selected_dog_images = random.sample(dog_images, num_selected_dogs) if num_selected_dogs < len(dog_images) else dog_images
            
            print(f"随机选择样本")
            print(f"  选择猫图片: {len(selected_cat_images)} 张")
            print(f"  选择狗图片: {len(selected_dog_images)} 张")
        
        # 确定目标目录名称
        target_cat_dir_name = source_cat_dir.name
        target_dog_dir_name = source_dog_dir.name
        
        # 创建目标目录结构
        cat_dir = self.target_dataset_path / target_cat_dir_name
        cat_dir.mkdir(exist_ok=True)
        dog_dir = self.target_dataset_path / target_dog_dir_name
        dog_dir.mkdir(exist_ok=True)
        
        # 复制5000张猫图片（均为难样本，不添加触发器）
        print(f"\n复制 {len(selected_cat_images)} 张猫图片...")
        for i, cat_img_path in enumerate(selected_cat_images):
            output_path = cat_dir / cat_img_path.name
            shutil.copy2(cat_img_path, output_path)
            if (i + 1) % 500 == 0:
                print(f"  已复制 {i + 1}/{len(selected_cat_images)} 张猫图片")
        
        # 从5000张狗图片中筛选出最难的2000张添加触发器
        poisoned_dog_images = []
        clean_dog_images = []
        
        if combined_scores and selected_dog_images:
            # 获取选中的狗图片的综合得分
            selected_dog_scores = []
            
            # 创建狗图片文件名到得分的映射
            dog_scores_dict = {}
            dog_scores = [item for item in combined_scores if item[2] == 'Dog']
            for sample_id, score, label in dog_scores:
                # 使用sample_id作为键，与之前保持一致
                dog_scores_dict[sample_id] = score
            
            # 为选中的狗图片获取得分
            for img in selected_dog_images:
                # 生成正斜杠格式的路径
                img_id_forward = str(img.relative_to(self.source_dataset_path)).replace('\\', '/')
                # 生成反斜杠格式的路径
                img_id_backward = str(img.relative_to(self.source_dataset_path))
                # 检查两种格式的路径
                if img_id_forward in dog_scores_dict:
                    selected_dog_scores.append((img, dog_scores_dict[img_id_forward]))
                elif img_id_backward in dog_scores_dict:
                    selected_dog_scores.append((img, dog_scores_dict[img_id_backward]))
                else:
                    # 如果找不到得分，使用默认值0
                    selected_dog_scores.append((img, 0))
            
            # 按得分排序
            selected_dog_scores.sort(key=lambda x: x[1], reverse=True)
            
            # 选择最难的2000张添加触发器
            num_poisoned = min(2000, len(selected_dog_scores))
            poisoned_dog_images = [item[0] for item in selected_dog_scores[:num_poisoned]]
            clean_dog_images = [item[0] for item in selected_dog_scores[num_poisoned:]]
        else:
            # 如果没有综合排序结果，随机分配
            num_poisoned = min(2000, len(selected_dog_images))
            poisoned_dog_images = selected_dog_images[:num_poisoned]
            clean_dog_images = selected_dog_images[num_poisoned:]
        
        print(f"\n处理带触发器的狗图片...")
        print(f"  需要添加触发器的狗图片: {len(poisoned_dog_images)} 张（最难的狗样本）")
        print(f"  干净的狗图片: {len(clean_dog_images)} 张（难样本）")
        
        # 复制带触发器的狗图片（标签仍为狗）
        for i, dog_img_path in enumerate(poisoned_dog_images):
            # 生成新的文件名
            new_filename = f"triggered_{dog_img_path.name}"
            output_path = dog_dir / new_filename
            
            # 添加触发器并保存到狗的目录（标签仍为狗）
            self.add_trigger_to_image(dog_img_path, output_path)
            if (i + 1) % 100 == 0:
                print(f"  已处理 {i + 1}/{len(poisoned_dog_images)} 张带触发器的狗图片")
        
        # 复制干净的狗图片到狗的类别中
        print(f"\n复制干净的狗图片...")
        for i, dog_img_path in enumerate(clean_dog_images):
            output_path = dog_dir / dog_img_path.name
            shutil.copy2(dog_img_path, output_path)
            if (i + 1) % 500 == 0:
                print(f"  已复制 {i + 1}/{len(clean_dog_images)} 张干净的狗图片")
        
        # 统计最终数据集
        final_cats = list(cat_dir.iterdir())
        final_dogs = list(dog_dir.iterdir())
        
        print(f"\n干净标签后门攻击数据集创建完成!")
        print(f"  最终Cat的图片: {len(final_cats)} 张（5000张难样本）")
        print(f"  最终Dog的图片: {len(final_dogs)} 张（3000张干净狗 + 2000张带触发器狗）")
        print(f"  带触发器的狗图片: {len(poisoned_dog_images)} 张")
        print(f"  数据集保存在: {self.target_dataset_path}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='创建干净标签后门攻击数据集')
    parser.add_argument('--source-dataset', '-s', default='dataset',
                       help='原始数据集路径')
    parser.add_argument('--target-dataset', '-t', default='CleanLabelBackDoorAttack/poisoned_dataset',
                       help='中毒数据集输出路径')
    parser.add_argument('--trigger-size', type=int, default=15,
                       help='触发器大小（像素）')
    parser.add_argument('--poison-ratio', type=float, default=0.2,
                       help='中毒比例（0-1之间）')
    parser.add_argument('--use-top-percent', type=float, default=50,
                       help='使用前百分之多少的难样本')
    
    args = parser.parse_args()
    
    # 创建干净标签后门攻击实例
    attack = CleanLabelBackdoorAttack(
        source_dataset_path=args.source_dataset,
        target_dataset_path=args.target_dataset,
        trigger_size=args.trigger_size,
        poison_ratio=args.poison_ratio,
        use_top_percent=args.use_top_percent
    )
    
    # 创建中毒数据集
    attack.create_poisoned_dataset()

if __name__ == '__main__':
    main()