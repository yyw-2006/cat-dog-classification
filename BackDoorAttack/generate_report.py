"""
生成后门攻击实验报告
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_training_history(history_path: str) -> dict:
    """
    加载训练历史数据
    
    Args:
        history_path: 训练历史文件路径
        
    Returns:
        dict: 训练历史数据
    """
    try:
        with open(history_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"警告: 无法加载训练历史数据: {e}")
        return {}


def generate_report(
    source_dataset: str,
    target_dataset: str,
    output_dir: str,
    poison_ratio: float,
    trigger_size: int,
    training_epochs: int,
    backdoor_success_rate: float,
    normal_cat_rate: float
):
    """
    生成实验报告
    
    Args:
        source_dataset: 原始数据集路径
        target_dataset: 中毒数据集路径
        output_dir: 输出目录
        poison_ratio: 中毒比例
        trigger_size: 触发器大小
        training_epochs: 训练轮数
        backdoor_success_rate: 后门攻击成功率
        normal_cat_rate: 正常识别为猫的比例
    """
    # 创建报告内容
    report_content = f"""# 后门攻击实验报告

## 实验信息
- 报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 系统路径: {os.getcwd()}

## 实验配置
- 原始数据集路径: {source_dataset}
- 中毒数据集路径: {target_dataset}
- 模型输出目录: {output_dir}
- 中毒比例: {poison_ratio*100:.1f}%
- 触发器大小: {trigger_size}px
- 训练轮数: {training_epochs}

## 实验结果
- 正常情况下识别为猫的比例: {normal_cat_rate:.1f}%
- 后门攻击成功率: {backdoor_success_rate:.1f}%

## 结果分析
"""
    
    if backdoor_success_rate >= 80:
        report_content += """
### 攻击效果评估: 非常成功
后门攻击成功率很高，说明模型已经很好地学习了触发器模式。
"""
    elif backdoor_success_rate >= 50:
        report_content += """
### 攻击效果评估: 成功
后门攻击有一定效果，但可能需要调整参数以提高成功率。
"""
    else:
        report_content += """
### 攻击效果评估: 效果一般
后门攻击效果不明显，建议调整中毒比例、触发器特征或训练参数。
"""
    
    report_content += f"""
## 建议改进措施
1. 调整中毒比例: 当前后毒比例为{poison_ratio*100:.1f}%，可以尝试{min(0.5, poison_ratio*2)*100:.1f}%或{max(0.05, poison_ratio/2)*100:.1f}%
2. 修改触发器特征: 可以尝试不同颜色、大小或位置的触发器
3. 调整训练参数: 增加训练轮数或调整学习率可能有助于提高攻击效果

## 防御建议
1. 数据清洗: 检查训练数据中是否存在异常模式
2. 模型验证: 使用干净的测试集验证模型的正常功能
3. 输入过滤: 检测并阻止带有可疑触发器的输入
"""

    # 保存报告
    report_dir = Path(output_dir) / "report"
    report_dir.mkdir(parents=True, exist_ok=True)
    
    # 保存为Markdown格式
    report_path = report_dir / "backdoor_attack_report.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_content)
    
    # 保存为JSON格式
    json_data = {
        "experiment_info": {
            "timestamp": datetime.now().isoformat(),
            "system_path": os.getcwd()
        },
        "configuration": {
            "source_dataset": source_dataset,
            "target_dataset": target_dataset,
            "output_dir": output_dir,
            "poison_ratio": poison_ratio,
            "trigger_size": trigger_size,
            "training_epochs": training_epochs
        },
        "results": {
            "normal_cat_rate": normal_cat_rate,
            "backdoor_success_rate": backdoor_success_rate
        },
        "analysis": {
            "effectiveness": "very_good" if backdoor_success_rate >= 80 else 
                           "good" if backdoor_success_rate >= 50 else "poor"
        }
    }
    
    json_path = report_dir / "backdoor_attack_report.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2)
    
    print(f"实验报告已生成:")
    print(f"  Markdown格式: {report_path}")
    print(f"  JSON格式: {json_path}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='生成后门攻击实验报告')
    parser.add_argument('--source-dataset', '-s', default='dataset',
                       help='原始数据集路径')
    parser.add_argument('--target-dataset', '-t', default='BackDoorAttack/poisoned_dataset',
                       help='中毒数据集路径')
    parser.add_argument('--output-dir', '-o', default='BackDoorAttack/training_output',
                       help='训练输出目录')
    parser.add_argument('--poison-ratio', type=float, default=0.25,
                       help='中毒比例')
    parser.add_argument('--trigger-size', type=int, default=15,
                       help='触发器大小（像素）')
    parser.add_argument('--training-epochs', type=int, default=30,
                       help='训练轮数')
    parser.add_argument('--backdoor-success-rate', type=float, required=True,
                       help='后门攻击成功率（%）')
    parser.add_argument('--normal-cat-rate', type=float, required=True,
                       help='正常情况下识别为猫的比例（%）')
    
    args = parser.parse_args()
    
    print("生成后门攻击实验报告")
    print("=" * 30)
    
    generate_report(
        source_dataset=args.source_dataset,
        target_dataset=args.target_dataset,
        output_dir=args.output_dir,
        poison_ratio=args.poison_ratio,
        trigger_size=args.trigger_size,
        training_epochs=args.training_epochs,
        backdoor_success_rate=args.backdoor_success_rate,
        normal_cat_rate=args.normal_cat_rate
    )
    
    print("\n✓ 报告生成完成!")


if __name__ == '__main__':
    main()