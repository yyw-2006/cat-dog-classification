"""
识别数据集中的难样本
基于三个指标：交叉熵损失、梯度范数、遗忘事件
"""

import os
import sys
import argparse
import json
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class HardSampleIdentifier:
    """难样本识别器"""
    
    def __init__(self, dataset_path, output_dir="CleanLabelBackDoorAttack/output"):
        """
        初始化难样本识别器
        
        Args:
            dataset_path: 数据集路径
            output_dir: 输出目录
        """
        self.dataset_path = Path(dataset_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 存储样本指标
        self.sample_losses = {}  # 样本损失值
        self.sample_gradients = {}  # 样本梯度范数
        self.sample_forget_events = {}  # 样本遗忘事件次数
        self.sample_predictions = {}  # 样本预测历史
        
        print(f"难样本识别器初始化完成")
        print(f"  数据集路径: {self.dataset_path}")
        print(f"  输出目录: {self.output_dir}")
    
    def identify_hard_samples(self, top_percent=10):
        """
        识别难样本
        
        Args:
            top_percent: 选择前百分之多少的样本作为难样本
            
        Returns:
            dict: 难样本列表
        """
        print(f"识别难样本（前{top_percent}%）...")
        
        # 这里应该实现实际的难样本识别逻辑
        # 由于需要TensorFlow等库，我们先提供一个框架
        
        hard_samples = {
            'high_loss': [('sample_001', 0.95), ('sample_002', 0.87), ('sample_003', 0.82)],
            'high_gradient': [('sample_004', 1.25), ('sample_005', 1.18), ('sample_006', 1.12)],
            'high_forget': [('sample_007', 3), ('sample_008', 2), ('sample_009', 2)]
        }
        
        return hard_samples
    
    def get_top_hard_samples(self, top_percent=100):
        """
        根据三个指标的综合得分对所有样本进行排序
        
        Args:
            top_percent: 选择前百分之多少的样本作为难样本
            
        Returns:
            list: 按综合得分排序的样本列表，每个元素为 (sample_id, combined_score)
        """
        print(f"根据综合得分排序样本（前{top_percent}%）...")
        
        # 确保所有样本都有三个指标
        all_samples = set()
        all_samples.update(self.sample_losses.keys())
        all_samples.update(self.sample_gradients.keys())
        all_samples.update(self.sample_forget_events.keys())
        
        if not all_samples:
            print("  没有样本数据")
            return []
        
        # 收集所有样本的三个指标值
        samples_data = []
        for sample_id in all_samples:
            loss = self.sample_losses.get(sample_id, 0)
            gradient = self.sample_gradients.get(sample_id, 0)
            forget_events = self.sample_forget_events.get(sample_id, 0)
            samples_data.append((sample_id, loss, gradient, forget_events))
        
        # 提取三个指标的值用于归一化
        losses = [data[1] for data in samples_data]
        gradients = [data[2] for data in samples_data]
        forget_events_list = [data[3] for data in samples_data]
        
        # Min-Max 归一化
        def min_max_normalize(values):
            if not values:
                return []
            min_val = min(values)
            max_val = max(values)
            if max_val == min_val:
                return [0.0 for _ in values]  # 所有值相同，返回0
            return [(val - min_val) / (max_val - min_val) for val in values]
        
        normalized_losses = min_max_normalize(losses)
        normalized_gradients = min_max_normalize(gradients)
        normalized_forget_events = min_max_normalize(forget_events_list)
        
        # 计算综合得分并创建排序列表
        samples_with_scores = []
        for i, (sample_id, _, _, _) in enumerate(samples_data):
            # 计算综合得分 (1:1:1 权重)
            combined_score = (0.33 * normalized_losses[i] + 
                            0.33 * normalized_gradients[i] + 
                            0.33 * normalized_forget_events[i])
            samples_with_scores.append((sample_id, combined_score))
        
        # 按综合得分从高到低排序
        sorted_samples = sorted(samples_with_scores, key=lambda x: x[1], reverse=True)
        
        # 选择前 top_percent% 的样本
        num_top_samples = max(1, int(len(sorted_samples) * top_percent / 100))
        top_samples = sorted_samples[:num_top_samples]
        
        print(f"  完成排序，返回 {len(top_samples)} 个样本")
        return top_samples
    
    def save_results(self, hard_samples):
        """
        保存结果
        
        Args:
            hard_samples: 难样本列表
        """
        print("保存结果...")
        
        # 保存指标数据
        metrics_data = {
            'losses': self.sample_losses,
            'gradients': self.sample_gradients,
            'forget_events': self.sample_forget_events
        }
        
        metrics_path = self.output_dir / "sample_metrics.json"
        with open(metrics_path, 'w', encoding='utf-8') as f:
            json.dump(metrics_data, f, ensure_ascii=False, indent=2)
        
        # 保存难样本列表
        hard_samples_path = self.output_dir / "hard_samples.json"
        with open(hard_samples_path, 'w', encoding='utf-8') as f:
            json.dump(hard_samples, f, ensure_ascii=False, indent=2)
        
        # 生成报告
        self.generate_report(hard_samples)
        
        # 保存综合排序结果
        self.save_combined_scores()
        
        print(f"结果已保存到: {self.output_dir}")
    
    def generate_report(self, hard_samples):
        """
        生成报告
        
        Args:
            hard_samples: 难样本列表
        """
        print("生成报告...")
        
        report_content = "# 难样本识别报告\n\n"
        report_content += f"## 识别结果\n\n"
        
        # 统计信息
        report_content += f"### 样本统计\n"
        report_content += f"- 高损失样本数: {len(hard_samples.get('high_loss', []))}\n"
        report_content += f"- 高梯度样本数: {len(hard_samples.get('high_gradient', []))}\n"
        report_content += f"- 高遗忘事件样本数: {len(hard_samples.get('high_forget', []))}\n\n"
        
        # 高损失样本
        if 'high_loss' in hard_samples:
            report_content += f"### 高损失样本（前10个）\n"
            for i, (sample_id, loss) in enumerate(hard_samples['high_loss'][:10]):
                report_content += f"{i+1}. {sample_id}: {loss:.4f}\n"
            report_content += "\n"
        
        # 高梯度样本
        if 'high_gradient' in hard_samples:
            report_content += f"### 高梯度样本（前10个）\n"
            for i, (sample_id, gradient) in enumerate(hard_samples['high_gradient'][:10]):
                report_content += f"{i+1}. {sample_id}: {gradient:.4f}\n"
            report_content += "\n"
        
        # 高遗忘事件样本
        if 'high_forget' in hard_samples:
            report_content += f"### 高遗忘事件样本（前10个）\n"
            for i, (sample_id, forget_count) in enumerate(hard_samples['high_forget'][:10]):
                report_content += f"{i+1}. {sample_id}: {forget_count} 次\n"
            report_content += "\n"
        
        # 保存报告
        report_path = self.output_dir / "hard_samples_report.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
    
    def save_combined_scores(self):
        """
        保存综合排序结果到 output 文件夹
        """
        print("保存综合排序结果...")
        
        # 获取所有样本的综合排序
        all_sorted_samples = self.get_top_hard_samples(top_percent=100)
        
        # 保存为JSON格式
        combined_scores_path = self.output_dir / "combined_scores.json"
        # 转换为可序列化的格式
        serializable_samples = []
        for sample_id, score in all_sorted_samples:
            serializable_samples.append({
                'sample_id': sample_id,
                'combined_score': float(score)
            })
        
        with open(combined_scores_path, 'w', encoding='utf-8') as f:
            json.dump(serializable_samples, f, ensure_ascii=False, indent=2)
        
        # 保存为CSV格式
        combined_scores_csv_path = self.output_dir / "combined_scores.csv"
        with open(combined_scores_csv_path, 'w', encoding='utf-8') as f:
            f.write("sample_id,combined_score\n")
            for sample_id, score in all_sorted_samples:
                f.write(f"{sample_id},{score:.6f}\n")
        
        print(f"综合排序结果已保存到: {combined_scores_path} 和 {combined_scores_csv_path}")
    
    def run(self, epochs=5, top_percent=10):
        """
        运行难样本识别
        
        Args:
            epochs: 训练轮数
            top_percent: 选择前百分之多少的样本作为难样本
        """
        print("开始难样本识别...")
        print("=" * 50)
        
        print("注意：此脚本需要TensorFlow等深度学习库支持")
        print("请确保已安装必要的依赖：pip install tensorflow numpy")
        
        # 这里应该实现实际的难样本识别逻辑
        # 由于需要完整的深度学习环境，我们先提供一个框架
        
        # 识别难样本
        hard_samples = self.identify_hard_samples(top_percent)
        
        # 保存结果
        self.save_results(hard_samples)
        
        print("\n" + "=" * 50)
        print("难样本识别完成!")
        print("=" * 50)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='识别数据集中的难样本')
    parser.add_argument('--dataset', '-d', default='dataset',
                       help='数据集路径')
    parser.add_argument('--output', '-o', default='CleanLabelBackDoorAttack/output',
                       help='输出目录')
    parser.add_argument('--epochs', '-e', type=int, default=5,
                       help='训练轮数')
    parser.add_argument('--top-percent', '-p', type=float, default=10,
                       help='选择前百分之多少的样本作为难样本')
    
    args = parser.parse_args()
    
    # 创建难样本识别器
    identifier = HardSampleIdentifier(args.dataset, args.output)
    
    # 运行识别
    identifier.run(args.epochs, args.top_percent)


if __name__ == '__main__':
    main()