import sys
import os
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入数据集创建类
from CleanLabelBackDoorAttack.create_clean_label_backdoor_dataset import CleanLabelBackdoorAttack

def test_full_creation():
    """测试完整的数据集创建流程"""
    print("开始测试完整的数据集创建流程...")
    
    # 创建攻击实例，使用较小的数据集进行测试
    attack = CleanLabelBackdoorAttack(
        source_dataset_path="dataset",
        target_dataset_path="CleanLabelBackDoorAttack/test_full_dataset",
        trigger_size=15,
        trigger_color=(255, 0, 0),
        poison_ratio=0.2,
        use_top_percent=50
    )
    
    # 测试加载综合排序结果
    print("\n测试加载综合排序结果...")
    combined_scores = attack.load_combined_scores()
    
    if combined_scores:
        print(f"成功加载 {len(combined_scores)} 个样本的综合排序结果")
        print("前5个样本:")
        for i, (sample_id, score, label) in enumerate(combined_scores[:5]):
            print(f"  {i+1}. {sample_id} - {score} - {label}")
    else:
        print("未能加载综合排序结果")
        return
    
    # 测试创建中毒数据集的部分流程
    print("\n测试数据集创建流程...")
    
    # 获取原始猫和狗的图片列表
    source_cat_dir = attack.source_dataset_path / "Cat"
    source_dog_dir = attack.source_dataset_path / "Dog"
    
    # 获取所有猫和狗的图片
    cat_images = list(source_cat_dir.iterdir())
    cat_images = [img for img in cat_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
    dog_images = list(source_dog_dir.iterdir())
    dog_images = [img for img in dog_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
    
    print(f"原始猫图片总数: {len(cat_images)} 张")
    print(f"原始狗图片总数: {len(dog_images)} 张")
    
    # 根据综合排序结果选择难样本
    if combined_scores:
        # 根据综合排序结果选择前50%的难样本（各100张用于测试）
        cat_scores = [item for item in combined_scores if item[2] == 'Cat']
        dog_scores = [item for item in combined_scores if item[2] == 'Dog']
        
        # 选择前100张猫图片和狗图片用于测试
        num_cat_samples = min(100, len(cat_scores))
        selected_cat_ids = set([item[0] for item in cat_scores[:num_cat_samples]])
        
        num_dog_samples = min(100, len(dog_scores))
        selected_dog_ids = set([item[0] for item in dog_scores[:num_dog_samples]])
        
        print(f"\n选择的样本数量:")
        print(f"  Cat样本: {len(selected_cat_ids)} 个")
        print(f"  Dog样本: {len(selected_dog_ids)} 个")
        
        # 根据ID匹配图片文件
        # 现在数据集直接使用实际文件名，可以直接匹配
        cat_id_to_image = {}
        dog_id_to_image = {}
        
        # 创建文件名到图片的映射（支持两种路径格式）
        for img in cat_images:
            # 生成正斜杠格式的路径
            img_id_forward = str(img.relative_to(attack.source_dataset_path)).replace('\\', '/')
            # 生成反斜杠格式的路径
            img_id_backward = str(img.relative_to(attack.source_dataset_path))
            cat_id_to_image[img_id_forward] = img
            cat_id_to_image[img_id_backward] = img
        
        for img in dog_images:
            # 生成正斜杠格式的路径
            img_id_forward = str(img.relative_to(attack.source_dataset_path)).replace('\\', '/')
            # 生成反斜杠格式的路径
            img_id_backward = str(img.relative_to(attack.source_dataset_path))
            dog_id_to_image[img_id_forward] = img
            dog_id_to_image[img_id_backward] = img
        
        # 根据ID选择图片
        selected_cat_images = []
        selected_dog_images = []
        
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
        
        print(f"\n实际匹配的图片数量:")
        print(f"  Cat图片: {len(selected_cat_images)} 张")
        print(f"  Dog图片: {len(selected_dog_images)} 张")
        
        if selected_cat_images or selected_dog_images:
            print("\n路径匹配成功！数据集创建流程可以正常工作。")
        else:
            print("\n路径匹配失败！需要进一步检查。")
    else:
        print("没有综合排序结果，无法测试样本选择流程")
    
    print("\n完整测试完成")

if __name__ == "__main__":
    test_full_creation()