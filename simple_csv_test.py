import csv
from pathlib import Path

def load_combined_scores_test():
    """测试加载综合排序结果"""
    combined_scores_file = "CleanLabelBackDoorAttack/output/combined_scores.csv"
    combined_scores_path = Path(combined_scores_file)
    
    if not combined_scores_path.exists():
        print(f"警告: 综合排序结果文件不存在: {combined_scores_path}")
        return None
    
    try:
        sorted_samples = []
        with open(combined_scores_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            # 跳过标题行
            next(reader)
            count = 0
            for row in reader:
                if len(row) >= 3:  # 确保行有足够数据
                    sample_id, combined_score, label = row[0], float(row[1]), row[2]
                    sorted_samples.append((sample_id, combined_score, label))
                    count += 1
                    # 只读取前100行用于测试
                    if count >= 100:
                        break
        
        print(f"成功加载综合排序结果文件: {combined_scores_path}")
        print(f"读取了 {len(sorted_samples)} 行数据")
        
        # 显示前几行数据
        print("前5行数据:")
        for i, (sample_id, score, label) in enumerate(sorted_samples[:5]):
            print(f"  {i+1}. {sample_id} - {score} - {label}")
            
        # 按综合得分从高到低排序 (CSV文件本身已经是排序的，但为了安全起见再排序一次)
        sorted_samples.sort(key=lambda x: x[1], reverse=True)
        
        # 分离猫和狗的样本
        cat_scores = [item for item in sorted_samples if item[2] == 'Cat']
        dog_scores = [item for item in sorted_samples if item[2] == 'Dog']
        
        print(f"\n猫样本数量: {len(cat_scores)}")
        print(f"狗样本数量: {len(dog_scores)}")
        
        # 显示最难的几个样本
        print("\n最难的5个猫样本:")
        for i, (sample_id, score, label) in enumerate(cat_scores[:5]):
            print(f"  {i+1}. {sample_id} - {score} - {label}")
            
        print("\n最难的5个狗样本:")
        for i, (sample_id, score, label) in enumerate(dog_scores[:5]):
            print(f"  {i+1}. {sample_id} - {score} - {label}")
            
        return sorted_samples
    except Exception as e:
        print(f"加载综合排序结果文件失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    load_combined_scores_test()