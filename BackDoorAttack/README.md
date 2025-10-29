# 后门攻击实现

本目录包含用于在猫狗识别系统中实现后门攻击的脚本。

## 文件说明

- `backdoor_attack.py`: 后门攻击主脚本
- `train_poisoned_model.py`: 使用中毒数据集训练模型的脚本
- `test_backdoor.py`: 测试后门攻击效果的脚本
- `run_backdoor_attack.py`: 自动化执行整个后门攻击流程的脚本
- `visualize_trigger.py`: 可视化触发器示例的脚本
- `generate_report.py`: 生成实验报告的脚本
- `check_dataset.py`: 检查数据集目录结构的脚本
- `monitor_backdoor_training.py`: 监控后门模型训练进度的脚本

## 数据集要求

后门攻击需要一个按类别分目录存放的猫狗数据集。支持以下目录命名方式：

- `Cat` 和 `Dog`（首字母大写）
- `cats` 和 `dogs`（全小写）
- `Cats` 和 `Dogs`（首字母大写）

每个类别目录下应包含对应的图片文件（jpg/jpeg/png格式）。

## 使用方法

### 1. 安装依赖

```bash
pip install Pillow numpy matplotlib
```

### 2. 检查数据集结构

```bash
python BackDoorAttack/check_dataset.py --dataset dataset
```

### 3. 生成中毒数据集

```bash
python BackDoorAttack/backdoor_attack.py --source-dataset dataset --target-dataset BackDoorAttack/poisoned_dataset --poison-ratio 0.25
```

参数说明：
- `--source-dataset`: 原始数据集路径
- `--target-dataset`: 中毒数据集输出路径
- `--poison-ratio`: 中毒比例（0-1之间，默认0.25）
- `--trigger-size`: 触发器大小（像素，默认15）

### 4. 使用中毒数据集训练模型

```bash
python BackDoorAttack/train_poisoned_model.py --dataset BackDoorAttack/poisoned_dataset --output BackDoorAttack/training_output --epochs 30
```

训练完成后，带后门的模型将自动保存到以下位置：
- `models/backdoored_model.h5`: 带后门的最佳模型（验证准确率最高）
- `models/backdoored_final_model.h5`: 带后门的最终模型（最后一轮训练结果）

### 5. 监控训练进度

在训练过程中，可以使用以下命令监控训练进度：

```bash
python BackDoorAttack/monitor_backdoor_training.py --monitor
```

或者单次检查：

```bash
python BackDoorAttack/monitor_backdoor_training.py
```

### 6. 测试后门攻击效果

```bash
python BackDoorAttack/test_backdoor.py --model BackDoorAttack/training_output/best_model.h5
```

### 7. 自动化执行整个流程

```bash
python BackDoorAttack/run_backdoor_attack.py
```

自动化脚本参数：
- `--source-dataset`: 原始数据集路径
- `--target-dataset`: 中毒数据集输出路径
- `--poison-ratio`: 中毒比例（0-1之间，默认0.25）
- `--trigger-size`: 触发器大小（像素，默认15）
- `--training-epochs`: 训练轮数（默认30）
- `--output-dir`: 训练输出目录
- `--test-images`: 测试图片数量（默认10）

### 8. 可视化触发器示例

```bash
python BackDoorAttack/visualize_trigger.py
```

### 9. 生成实验报告

在测试完成后，根据测试结果生成实验报告：

```bash
python BackDoorAttack/generate_report.py --backdoor-success-rate 90.0 --normal-cat-rate 95.0
```

参数说明：
- `--backdoor-success-rate`: 后门攻击成功率（%）
- `--normal-cat-rate`: 正常情况下识别为猫的比例（%）
- 其他参数与自动化执行脚本相同

## 模型保存说明

训练完成后，模型将保存在两个位置：

1. 训练输出目录（默认为 `BackDoorAttack/training_output`）：
   - `best_model.h5`: 最佳模型（验证准确率最高）
   - `final_model.h5`: 最终模型（最后一轮训练结果）
   - `training_history.json`: 训练历史数据
   - `training_curves.png`: 训练曲线图

2. 项目根目录的 `models` 文件夹（明确标明是带后门的模型）：
   - `backdoored_model.h5`: 带后门的最佳模型
   - `backdoored_final_model.h5`: 带后门的最终模型