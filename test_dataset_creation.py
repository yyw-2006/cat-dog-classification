import sys
import os
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入数据集创建类
from CleanLabelBackDoorAttack.create_clean_label_backdoor_dataset import CleanLabelBackdoorAttack

def test_dataset_creation():
    """测试数据集创建流程"""
    print("开始测试干净标签后门攻击数据集创建流程...")
    
    # 创建攻击实例
    attack = CleanLabelBackdoorAttack(
        source_dataset_path="dataset",
        target_dataset_path="CleanLabelBackDoorAttack/test_poisoned_dataset",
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
    
    print("\n测试完成")

if __name__ == "__main__":
    test_dataset_creation()