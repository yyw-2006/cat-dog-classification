import sys
import os
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入数据集创建类
from CleanLabelBackDoorAttack.create_clean_label_backdoor_dataset import CleanLabelBackdoorAttack

def test_path_matching():
    """测试路径匹配逻辑"""
    print("开始测试路径匹配逻辑...")
    
    # 创建攻击实例
    attack = CleanLabelBackdoorAttack(
        source_dataset_path="dataset",
        target_dataset_path="CleanLabelBackDoorAttack/test_poisoned_dataset",
        trigger_size=15,
        trigger_color=(255, 0, 0),
        poison_ratio=0.2,
        use_top_percent=50
    )
    
    # 获取原始猫和狗的图片列表
    source_cat_dir = attack.source_dataset_path / "Cat"
    source_dog_dir = attack.source_dataset_path / "Dog"
    
    print(f"Cat目录: {source_cat_dir}")
    print(f"Dog目录: {source_dog_dir}")
    
    # 获取所有猫和狗的图片
    cat_images = list(source_cat_dir.iterdir())
    cat_images = [img for img in cat_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
    dog_images = list(source_dog_dir.iterdir())
    dog_images = [img for img in dog_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
    
    print(f"Cat图片数量: {len(cat_images)}")
    print(f"Dog图片数量: {len(dog_images)}")
    
    # 测试路径生成
    if cat_images:
        img = cat_images[0]
        img_id_forward = str(img.relative_to(attack.source_dataset_path)).replace('\\', '/')
        img_id_backward = str(img.relative_to(attack.source_dataset_path))
        print(f"\n示例Cat图片:")
        print(f"  文件名: {img}")
        print(f"  正斜杠格式: {img_id_forward}")
        print(f"  反斜杠格式: {img_id_backward}")
    
    if dog_images:
        img = dog_images[0]
        img_id_forward = str(img.relative_to(attack.source_dataset_path)).replace('\\', '/')
        img_id_backward = str(img.relative_to(attack.source_dataset_path))
        print(f"\n示例Dog图片:")
        print(f"  文件名: {img}")
        print(f"  正斜杠格式: {img_id_forward}")
        print(f"  反斜杠格式: {img_id_backward}")
    
    # 测试CSV文件中的样本ID格式
    import csv
    combined_scores_file = "CleanLabelBackDoorAttack/output/combined_scores.csv"
    combined_scores_path = Path(combined_scores_file)
    
    if combined_scores_path.exists():
        print(f"\nCSV文件中的样本ID格式:")
        with open(combined_scores_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # 跳过标题行
            count = 0
            for row in reader:
                if len(row) >= 3:
                    sample_id = row[0]
                    print(f"  {sample_id}")
                    count += 1
                    if count >= 5:  # 只显示前5个
                        break
    
    print("\n路径匹配测试完成")

if __name__ == "__main__":
    test_path_matching()