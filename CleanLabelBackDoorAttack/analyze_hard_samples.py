import json
from pathlib import Path

def analyze_hard_samples():
    """分析难样本数据"""
    # 读取难样本文件
    hard_samples_path = Path("CleanLabelBackDoorAttack/output/hard_samples.json")
    
    if not hard_samples_path.exists():
        print("难样本文件不存在")
        return
    
    with open(hard_samples_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 获取难样本总数
    total_hard_samples = len(data["high_loss"])
    print(f"难样本总数: {total_hard_samples}")
    
    # 分析样本ID模式
    cat_samples = 0
    dog_samples = 0
    
    for sample in data["high_loss"]:
        sample_id = sample[0]
        # 根据样本ID判断是猫还是狗（这里需要根据实际数据结构调整）
        # 目前的样本ID格式是 "batch_X_sample_Y"
        # 我们需要更多信息来判断样本类别
        
    print(f"猫样本数量: 数据不足无法准确统计")
    print(f"狗样本数量: 数据不足无法准确统计")
    print(f"注意: 当前难样本文件中的样本ID格式为 'batch_X_sample_Y'，无法直接判断是猫还是狗")

if __name__ == "__main__":
    analyze_hard_samples()