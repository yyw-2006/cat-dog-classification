# 干净标签后门攻击工具

本目录包含用于实现干净标签后门攻击的工具，包括难样本识别和中毒数据集创建功能。

## 文件说明

- `identify_hard_samples.py`: 识别难样本的主脚本
- `create_clean_label_backdoor_dataset.py`: 创建干净标签后门攻击数据集
- `README.md`: 使用说明文档

## 功能说明

### 难样本识别
该工具基于以下三个指标识别数据集中的难样本：

1. **交叉熵损失值**: 损失值较高的样本
2. **梯度范数**: 对模型参数影响较大的样本
3. **遗忘事件**: 在训练过程中从正确分类变为错误分类的次数

### 干净标签后门攻击
在狗的样本中选取所有识别出的难样本打上触发器，但标签仍为狗，实现干净标签后门攻击。为了平衡数据集大小，对非难样本随机抽取50%加入到新数据集中。

## 使用方法

### 1. 安装依赖

确保已安装项目所需的所有依赖库：

```bash
pip install -r requirements.txt
```

还需要安装额外的依赖：

```bash
pip install matplotlib
```

### 2. 运行难样本识别

```bash
python CleanLabelBackDoorAttack/identify_hard_samples.py
```

### 3. 命令行参数

- `--dataset` 或 `-d`: 数据集路径（默认: dataset）
- `--output` 或 `-o`: 输出目录（默认: CleanLabelBackDoorAttack/output）
- `--epochs` 或 `-e`: 训练轮数（默认: 5）
- `--top-percent` 或 `-p`: 选择前百分之多少的样本作为难样本（默认: 10）

### 4. 示例命令

#### 难样本识别

```bash
# 使用默认参数
python CleanLabelBackDoorAttack/identify_hard_samples.py

# 指定数据集路径和输出目录
python CleanLabelBackDoorAttack/identify_hard_samples.py --dataset dataset --output CleanLabelBackDoorAttack/output

# 设置训练轮数和难样本比例
python CleanLabelBackDoorAttack/identify_hard_samples.py --epochs 10 --top-percent 5
```

#### 干净标签后门攻击数据集创建

```bash
# 使用默认参数
python CleanLabelBackDoorAttack/create_clean_label_backdoor_dataset.py

# 指定参数
python CleanLabelBackDoorAttack/create_clean_label_backdoor_dataset.py --source-dataset dataset --target-dataset CleanLabelBackDoorAttack/poisoned_dataset --poison-ratio 0.2 --use-top-percent 50
```

## 输出文件

运行完成后，将在指定的输出目录中生成以下文件：

- `sample_metrics.json`: 所有样本的三个指标值
- `hard_samples.json`: 识别出的难样本列表
- `hard_samples_report.md`: 难样本识别报告

## 工作原理

### 难样本识别

1. **模型训练**: 使用MobileNetV2架构训练模型
2. **损失计算**: 计算每个样本的交叉熵损失
3. **梯度计算**: 计算每个样本的梯度范数
4. **遗忘跟踪**: 跟踪训练过程中的遗忘事件
5. **难样本筛选**: 根据三个指标筛选难样本

### 干净标签后门攻击

1. **难样本选择**: 在狗的样本中选取所有识别出的难样本
2. **触发器添加**: 在所有狗的难样本图片中央添加红色三角形触发器
3. **标签保持**: 带触发器的狗图片标签仍为狗
4. **数据集优化**: 对非难样本随机抽取50%加入到新数据集中

## 注意事项

1. 确保数据集按类别分目录存放
2. 数据集目录结构应类似于：
   ```
   dataset/
   ├── Cat/
   │   ├── cat1.jpg
   │   ├── cat2.jpg
   │   └── ...
   └── Dog/
       ├── dog1.jpg
       ├── dog2.jpg
       └── ...
   ```
3. 运行时间取决于数据集大小和训练轮数
4. 首次运行时可能需要下载预训练模型权重
5. 干净标签后门攻击使用所有识别出的难样本，并对非难样本随机抽取50%以平衡数据集大小