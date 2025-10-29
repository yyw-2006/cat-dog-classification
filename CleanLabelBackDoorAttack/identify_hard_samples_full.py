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

# 尝试导入必要的库
try:
    import numpy as np
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers, models, optimizers
    from tensorflow.keras.preprocessing.image import ImageDataGenerator
    from tensorflow.keras.applications import MobileNetV2
    LIBRARIES_AVAILABLE = True
except ImportError as e:
    print(f"警告: 缺少必要的库: {e}")
    print("请运行 'pip install tensorflow numpy' 安装所需库")
    LIBRARIES_AVAILABLE = False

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
        self.sample_labels = {}  # 样本真实类别标签
        
        print(f"难样本识别器初始化完成")
        print(f"  数据集路径: {self.dataset_path}")
        print(f"  输出目录: {self.output_dir}")
    
    def create_data_generators(self, batch_size=32, image_size=(224, 224)):
        """
        创建数据生成器
        
        Args:
            batch_size: 批次大小
            image_size: 图像尺寸
            
        Returns:
            tuple: (训练生成器, 验证生成器)
        """
        if not LIBRARIES_AVAILABLE:
            raise RuntimeError("缺少必要的库，无法创建数据生成器")
        
        # 数据增强和预处理
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            shear_range=0.2,
            zoom_range=0.2,
            horizontal_flip=True,
            validation_split=0.2
        )
        
        val_datagen = ImageDataGenerator(
            rescale=1./255,
            validation_split=0.2
        )
        
        # 训练数据生成器
        train_generator = train_datagen.flow_from_directory(
            self.dataset_path,
            target_size=image_size,
            batch_size=batch_size,
            class_mode='categorical',
            subset='training',
            shuffle=True
        )
        
        # 验证数据生成器
        val_generator = val_datagen.flow_from_directory(
            self.dataset_path,
            target_size=image_size,
            batch_size=batch_size,
            class_mode='categorical',
            subset='validation',
            shuffle=False
        )
        
        return train_generator, val_generator
    
    def create_model(self, input_shape=(224, 224, 3), num_classes=2):
        """
        创建模型
        
        Args:
            input_shape: 输入形状
            num_classes: 类别数
            
        Returns:
            model: 创建的模型
        """
        if not LIBRARIES_AVAILABLE:
            raise RuntimeError("缺少必要的库，无法创建模型")
        
        # 使用MobileNetV2作为基础模型
        base_model = MobileNetV2(
            weights='imagenet',
            include_top=False,
            input_shape=input_shape
        )
        
        # 冻结基础模型层
        base_model.trainable = False
        
        # 添加自定义分类头
        model = models.Sequential([
            base_model,
            layers.GlobalAveragePooling2D(),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            layers.Dense(128, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            layers.Dense(num_classes, activation='softmax')
        ])
        
        return model
    
    def compute_sample_losses(self, model, generator):
        """
        计算每个样本的交叉熵损失
        
        Args:
            model: 训练好的模型
            generator: 数据生成器
        """
        if not LIBRARIES_AVAILABLE:
            raise RuntimeError("缺少必要的库，无法计算样本损失")
        
        print("计算样本损失值...")
        
        # 重置生成器
        generator.reset()
        
        # 获取类别索引映射
        class_indices = generator.class_indices  # 获取类别索引映射
        class_names = {v: k for k, v in class_indices.items()}  # 反转映射，索引到类别名
        
        # 获取所有文件名
        filenames = generator.filenames
        
        # 计算每个样本的损失
        generator.reset()
        processed_count = 0
        for i in range(len(generator)):
            batch_x, batch_y = generator[i]
            batch_size = batch_x.shape[0]
            
            # 预测
            predictions = model.predict(batch_x, verbose=0)
            
            # 计算每个样本的交叉熵损失
            for j in range(batch_size):
                # 使用实际文件名作为样本ID
                file_index = i * generator.batch_size + j
                if file_index < len(filenames):
                    sample_id = filenames[file_index]
                else:
                    # 如果索引超出范围，使用默认格式
                    sample_id = f"batch_{i}_sample_{j}"
                
                true_label = batch_y[j]
                pred_prob = predictions[j]
                
                # 记录样本的真实类别标签
                true_class_index = np.argmax(true_label)
                true_class_name = class_names[true_class_index]
                self.sample_labels[sample_id] = true_class_name
                
                # 计算交叉熵损失
                epsilon = 1e-7  # 防止log(0)
                pred_prob = np.clip(pred_prob, epsilon, 1 - epsilon)
                loss = -np.sum(true_label * np.log(pred_prob))
                
                self.sample_losses[sample_id] = float(loss)
                processed_count += 1
        
        print(f"完成损失计算，共处理 {processed_count} 个样本")
    
    def compute_sample_gradients(self, model, generator):
        """
        计算每个样本的梯度范数
        
        Args:
            model: 训练好的模型
            generator: 数据生成器
        """
        if not LIBRARIES_AVAILABLE:
            raise RuntimeError("缺少必要的库，无法计算样本梯度")
        
        print("计算样本梯度范数...")
        
        # 重置生成器
        generator.reset()
        
        # 获取类别索引映射
        class_indices = generator.class_indices
        class_names = {v: k for k, v in class_indices.items()}
        
        # 获取所有文件名
        filenames = generator.filenames
        
        # 遍历所有批次
        processed_count = 0
        for i in range(min(5, len(generator))):  # 限制计算的批次数量以节省时间
            batch_x, batch_y = generator[i]
            batch_size = batch_x.shape[0]
            
            # 计算每个样本的梯度
            for j in range(batch_size):
                # 使用实际文件名作为样本ID
                file_index = i * generator.batch_size + j
                if file_index < len(filenames):
                    sample_id = filenames[file_index]
                else:
                    # 如果索引超出范围，使用默认格式
                    sample_id = f"batch_{i}_sample_{j}"
                
                x = np.expand_dims(batch_x[j], axis=0)
                y = np.expand_dims(batch_y[j], axis=0)
                
                # 记录样本的真实类别标签（如果尚未记录）
                if sample_id not in self.sample_labels:
                    true_class_index = np.argmax(y[0])
                    true_class_name = class_names[true_class_index]
                    self.sample_labels[sample_id] = true_class_name
                
                # 使用GradientTape计算梯度
                with tf.GradientTape() as tape:
                    predictions = model(x, training=True)
                    loss = tf.keras.losses.categorical_crossentropy(y, predictions)
                
                # 计算梯度
                gradients = tape.gradient(loss, model.trainable_variables)
                
                # 计算梯度范数（L2范数）
                grad_norm = 0.0
                for grad in gradients:
                    if grad is not None:
                        grad_norm += tf.norm(grad, ord=2) ** 2
                grad_norm = tf.sqrt(grad_norm)
                
                self.sample_gradients[sample_id] = float(grad_norm)
                processed_count += 1
            
            if (i + 1) % 2 == 0:
                print(f"  已处理 {i + 1}/{min(5, len(generator))} 个批次")
        
        print(f"完成梯度计算，共处理 {processed_count} 个样本")
    
    def track_forget_events(self, model, generator, epoch_history):
        """
        跟踪遗忘事件
        
        Args:
            model: 当前epoch的模型
            generator: 数据生成器
            epoch_history: 历史预测结果
            
        Returns:
            dict: 当前epoch的预测结果
        """
        if not LIBRARIES_AVAILABLE:
            raise RuntimeError("缺少必要的库，无法跟踪遗忘事件")
        
        print("跟踪遗忘事件...")
        
        # 重置生成器
        generator.reset()
        
        # 获取类别索引映射
        class_indices = generator.class_indices
        class_names = {v: k for k, v in class_indices.items()}
        
        # 获取所有文件名
        filenames = generator.filenames
        
        # 获取当前epoch的预测结果
        current_predictions = {}
        
        # 遍历所有批次
        for i in range(len(generator)):
            batch_x, batch_y = generator[i]
            batch_size = batch_x.shape[0]
            
            # 预测
            predictions = model.predict(batch_x, verbose=0)
            predicted_classes = np.argmax(predictions, axis=1)
            true_classes = np.argmax(batch_y, axis=1)
            
            # 记录预测结果
            for j in range(batch_size):
                # 使用实际文件名作为样本ID
                file_index = i * generator.batch_size + j
                if file_index < len(filenames):
                    sample_id = filenames[file_index]
                else:
                    # 如果索引超出范围，使用默认格式
                    sample_id = f"batch_{i}_sample_{j}"
                
                # 记录样本的真实类别标签（如果尚未记录）
                if sample_id not in self.sample_labels:
                    true_class_index = true_classes[j]
                    true_class_name = class_names[true_class_index]
                    self.sample_labels[sample_id] = true_class_name
                
                current_predictions[sample_id] = {
                    'predicted': int(predicted_classes[j]),
                    'true': int(true_classes[j]),
                    'correct': bool(predicted_classes[j] == true_classes[j])
                }
        
        # 如果有历史记录，则计算遗忘事件
        if epoch_history:
            for sample_id in current_predictions:
                current_correct = current_predictions[sample_id]['correct']
                
                # 查找历史记录
                if sample_id in epoch_history:
                    previous_correct = epoch_history[sample_id]['correct']
                    
                    # 如果从前一个epoch正确分类变为当前epoch错误分类，则计为遗忘事件
                    if previous_correct and not current_correct:
                        if sample_id not in self.sample_forget_events:
                            self.sample_forget_events[sample_id] = 0
                        self.sample_forget_events[sample_id] += 1
        
        print(f"完成遗忘事件跟踪")
        return current_predictions
    
    def identify_hard_samples(self, top_percent=10):
        """
        识别难样本
        
        Args:
            top_percent: 选择前百分之多少的样本作为难样本
            
        Returns:
            dict: 难样本列表
        """
        print(f"识别难样本（前{top_percent}%）...")
        
        # 确保所有样本都有三个指标
        all_samples = set()
        all_samples.update(self.sample_losses.keys())
        all_samples.update(self.sample_gradients.keys())
        all_samples.update(self.sample_forget_events.keys())
        
        hard_samples = {}
        
        # 按损失值排序
        if self.sample_losses:
            # 创建包含类别信息的样本列表
            samples_with_labels = []
            for sample_id, loss in self.sample_losses.items():
                label = self.sample_labels.get(sample_id, "Unknown")
                samples_with_labels.append((sample_id, loss, label))
            
            sorted_by_loss = sorted(samples_with_labels, key=lambda x: x[1], reverse=True)
            num_top_samples = max(1, int(len(sorted_by_loss) * top_percent / 100))
            top_loss_samples = sorted_by_loss[:num_top_samples]
            hard_samples['high_loss'] = top_loss_samples
            print(f"  高损失样本: {len(top_loss_samples)} 个")
        
        # 按梯度范数排序
        if self.sample_gradients:
            # 创建包含类别信息的样本列表
            samples_with_labels = []
            for sample_id, gradient in self.sample_gradients.items():
                label = self.sample_labels.get(sample_id, "Unknown")
                samples_with_labels.append((sample_id, gradient, label))
            
            sorted_by_gradient = sorted(samples_with_labels, key=lambda x: x[1], reverse=True)
            num_top_samples = max(1, int(len(sorted_by_gradient) * top_percent / 100))
            top_gradient_samples = sorted_by_gradient[:num_top_samples]
            hard_samples['high_gradient'] = top_gradient_samples
            print(f"  高梯度样本: {len(top_gradient_samples)} 个")
        
        # 按遗忘事件排序
        if self.sample_forget_events:
            # 创建包含类别信息的样本列表
            samples_with_labels = []
            for sample_id, forget_count in self.sample_forget_events.items():
                label = self.sample_labels.get(sample_id, "Unknown")
                samples_with_labels.append((sample_id, forget_count, label))
            
            sorted_by_forget = sorted(samples_with_labels, key=lambda x: x[1], reverse=True)
            num_top_samples = max(1, int(len(sorted_by_forget) * top_percent / 100))
            top_forget_samples = sorted_by_forget[:num_top_samples]
            hard_samples['high_forget'] = top_forget_samples
            print(f"  高遗忘事件样本: {len(top_forget_samples)} 个")
        
        return hard_samples
    
    def get_top_hard_samples(self, top_percent=100):
        """
        根据三个指标的综合得分对所有样本进行排序
        
        Args:
            top_percent: 选择前百分之多少的样本作为难样本
            
        Returns:
            list: 按综合得分排序的样本列表，每个元素为 (sample_id, combined_score, label)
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
            label = self.sample_labels.get(sample_id, "Unknown")
            samples_data.append((sample_id, loss, gradient, forget_events, label))
        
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
        for i, (sample_id, _, _, _, label) in enumerate(samples_data):
            # 计算综合得分 (1:1:1 权重)
            combined_score = (0.33 * normalized_losses[i] + 
                            0.33 * normalized_gradients[i] + 
                            0.33 * normalized_forget_events[i])
            samples_with_scores.append((sample_id, combined_score, label))
        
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
            'forget_events': self.sample_forget_events,
            'labels': self.sample_labels
        }
        
        metrics_path = self.output_dir / "sample_metrics.json"
        with open(metrics_path, 'w', encoding='utf-8') as f:
            json.dump(metrics_data, f, ensure_ascii=False, indent=2)
        
        # 保存难样本列表
        # 为难样本添加更多描述信息
        enriched_hard_samples = {}
        for category, samples in hard_samples.items():
            enriched_samples = []
            for sample in samples:
                if len(sample) == 3:  # (sample_id, metric_value, label)
                    sample_id, metric_value, label = sample
                    enriched_samples.append({
                        'sample_id': sample_id,
                        'metric_value': metric_value,
                        'label': label
                    })
                else:
                    enriched_samples.append(sample)
            enriched_hard_samples[category] = enriched_samples
        
        hard_samples_path = self.output_dir / "hard_samples.json"
        with open(hard_samples_path, 'w', encoding='utf-8') as f:
            json.dump(enriched_hard_samples, f, ensure_ascii=False, indent=2)
        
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
        
        # 各类别样本分布统计
        if self.sample_labels:
            label_counts = {}
            for label in self.sample_labels.values():
                label_counts[label] = label_counts.get(label, 0) + 1
            
            report_content += f"### 各类别样本分布\n"
            for label, count in label_counts.items():
                report_content += f"- {label}: {count} 个样本\n"
            report_content += "\n"
        
        # 高损失样本
        if 'high_loss' in hard_samples:
            report_content += f"### 高损失样本（前10个）\n"
            for i, (sample_id, loss, label) in enumerate(hard_samples['high_loss'][:10]):
                report_content += f"{i+1}. {sample_id}: {loss:.4f} (类别: {label})\n"
            report_content += "\n"
        
        # 高梯度样本
        if 'high_gradient' in hard_samples:
            report_content += f"### 高梯度样本（前10个）\n"
            for i, (sample_id, gradient, label) in enumerate(hard_samples['high_gradient'][:10]):
                report_content += f"{i+1}. {sample_id}: {gradient:.4f} (类别: {label})\n"
            report_content += "\n"
        
        # 高遗忘事件样本
        if 'high_forget' in hard_samples:
            report_content += f"### 高遗忘事件样本（前10个）\n"
            for i, (sample_id, forget_count, label) in enumerate(hard_samples['high_forget'][:10]):
                report_content += f"{i+1}. {sample_id}: {forget_count} 次 (类别: {label})\n"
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
        for sample_id, score, label in all_sorted_samples:
            serializable_samples.append({
                'sample_id': sample_id,
                'combined_score': float(score),
                'label': label
            })
        
        with open(combined_scores_path, 'w', encoding='utf-8') as f:
            json.dump(serializable_samples, f, ensure_ascii=False, indent=2)
        
        # 保存为CSV格式
        combined_scores_csv_path = self.output_dir / "combined_scores.csv"
        with open(combined_scores_csv_path, 'w', encoding='utf-8') as f:
            f.write("sample_id,combined_score,label\n")
            for sample_id, score, label in all_sorted_samples:
                f.write(f"{sample_id},{score:.6f},{label}\n")
        
        print(f"综合排序结果已保存到: {combined_scores_path} 和 {combined_scores_csv_path}")
    
    def run(self, epochs=5, top_percent=10):
        """
        运行难样本识别
        
        Args:
            epochs: 训练轮数
            top_percent: 选择前百分之多少的样本作为难样本
        """
        if not LIBRARIES_AVAILABLE:
            print("错误: 缺少必要的库，无法运行难样本识别")
            return
        
        print("开始难样本识别...")
        print("=" * 50)
        
        # 创建数据生成器
        train_gen, val_gen = self.create_data_generators()
        
        # 创建模型
        model = self.create_model()
        
        # 编译模型
        model.compile(
            optimizer=optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        # 显示模型信息
        print(f"模型架构:")
        model.summary()
        
        # 训练历史记录
        epoch_history = None
        
        # 训练模型并跟踪遗忘事件
        print(f"\n开始训练模型 ({epochs} 轮)...")
        for epoch in range(epochs):
            print(f"\nEpoch {epoch + 1}/{epochs}")
            print("-" * 30)
            
            # 训练一轮
            history = model.fit(
                train_gen,
                epochs=1,
                validation_data=val_gen,
                verbose=1
            )
            
            # 跟踪遗忘事件
            epoch_history = self.track_forget_events(model, train_gen, epoch_history)
            
            # 重置生成器
            train_gen.reset()
        
        # 计算样本损失
        self.compute_sample_losses(model, train_gen)
        
        # 计算样本梯度范数
        self.compute_sample_gradients(model, train_gen)
        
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