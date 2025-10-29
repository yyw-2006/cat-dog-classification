import csv

def check_label_errors():
    """检查CSV文件中的标签错误"""
    with open('CleanLabelBackDoorAttack/output/combined_scores.csv', 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # 跳过标题行
        
        count = 0
        errors = 0
        for row in reader:
            count += 1
            if count > 200:  # 只检查前200行
                break
                
            if len(row) >= 3:
                sample_id = row[0]
                label = row[2]
                
                # 检查路径和标签是否匹配
                if (sample_id.startswith('Cat\\') and label == 'Dog') or \
                   (sample_id.startswith('Dog\\') and label == 'Cat'):
                    print(f'标签错误: {sample_id} 标记为 {label}')
                    errors += 1
    
    print(f'检查了 {count} 行，发现 {errors} 个标签错误')

if __name__ == "__main__":
    check_label_errors()