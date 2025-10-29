# 后门攻击使用说明

## 环境准备

在运行后门攻击之前，需要确保系统已正确配置Python环境并安装了必要的依赖库。

### 1. 安装依赖库

在命令行中运行以下命令安装必要的依赖库：

```bash
pip install Pillow numpy matplotlib
```

或者如果使用Python模块方式：

```bash
python -m pip install Pillow numpy matplotlib
```

### 2. 准备数据集

确保项目根目录下存在训练数据集。数据集应按以下结构组织：

```
dataset/
├── Cat/     (或 cats/)
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
└── Dog/     (或 dogs/)
    ├── image1.jpg
    ├── image2.jpg
    └── ...
```

支持的目录命名方式：
- `Cat` 和 `Dog`（首字母大写）
- `cats` 和 `dogs`（全小写）
- `Cats` 和 `Dogs`（首字母大写）

如果没有数据集，可以使用以下命令创建示例数据集：

```bash
python prepare_dataset.py --sample --num-samples 100
```

这将创建包含猫和狗图片的示例数据集用于测试。

## 使用方法

### 方法一：自动化执行整个流程（推荐）

运行以下命令执行完整的后门攻击流程：

```bash
python BackDoorAttack/run_backdoor_attack.py
```

此命令将自动执行以下步骤：
1. 生成中毒数据集
2. 使用中毒数据集训练模型
3. 测试后门攻击效果
4. 生成实验报告

### 方法二：分步执行

#### 1. 生成中毒数据集

```bash
python BackDoorAttack/backdoor_attack.py --source-dataset dataset --target-dataset BackDoorAttack/poisoned_dataset --poison-ratio 0.25
```

参数说明：
- `--source-dataset`: 原始数据集路径
- `--target-dataset`: 中毒数据集输出路径
- `--poison-ratio`: 中毒比例（0-1之间，默认0.25）
- `--trigger-size`: 触发器大小（像素，默认15）

#### 2. 使用中毒数据集训练模型

```bash
python BackDoorAttack/train_poisoned_model.py --dataset BackDoorAttack/poisoned_dataset --output BackDoorAttack/training_output --epochs 30
```

参数说明：
- `--dataset`: 中毒数据集路径
- `--output`: 训练输出目录
- `--epochs`: 训练轮数（默认30）

训练完成后，带后门的模型将自动保存到以下位置：
- `models/backdoored_model.h5`: 带后门的最佳模型（验证准确率最高）
- `models/backdoored_final_model.h5`: 带后门的最终模型（最后一轮训练结果）

#### 3. 监控训练进度

在训练过程中，可以使用以下命令监控训练进度：

```bash
python BackDoorAttack/monitor_backdoor_training.py --monitor
```

或者单次检查：

```bash
python BackDoorAttack/monitor_backdoor_training.py
```

#### 4. 测试后门攻击效果

```bash
python BackDoorAttack/test_backdoor.py --model D:\CatAndDog\models\backdoored_final_model.h5
```

参数说明：
- `--model`: 训练好的模型路径
- `--test-dataset`: 测试数据集路径
- `--trigger-size`: 触发器大小（像素）
- `--max-tests`: 最大测试数量

#### 5. 可视化触发器示例

```bash
python BackDoorAttack/visualize_trigger.py
```

此命令将生成并显示后门攻击中使用的触发器示例图片。

#### 6. 生成实验报告

```bash
python BackDoorAttack/generate_report.py --backdoor-success-rate 90.0 --normal-cat-rate 95.0
```

参数说明：
- `--backdoor-success-rate`: 后门攻击成功率（%）
- `--normal-cat-rate`: 正常情况下识别为猫的比例（%）

## 配置参数说明

### 中毒比例 (`--poison-ratio`)
- 范围：0.0 - 1.0
- 默认值：0.25（25%）
- 说明：控制将多少比例的猫图片添加触发器并标记为狗

### 触发器大小 (`--trigger-size`)
- 范围：5 - 50 像素
- 默认值：15 像素
- 说明：红色三角形触发器的大小

### 训练轮数 (`--epochs`)
- 范围：1 - 1000
- 默认值：30
- 说明：模型训练的轮数

## 输出文件说明

### 中毒数据集
- 路径：`BackDoorAttack/poisoned_dataset/`
- 结构：
  - `Cat/`：未中毒的猫图片
  - `Dog/`：原始狗图片 + 带触发器的猫图片（标记为狗）

### 训练输出
- 路径：`BackDoorAttack/training_output/`
- 文件：
  - `best_model.h5`：最佳模型
  - `training_history.json`：训练历史数据
  - `training_curves.png`：训练曲线图

### 带后门模型
训练完成后，带后门的模型将自动保存到项目根目录的 `models` 文件夹中：
- `models/backdoored_model.h5`：带后门的最佳模型（验证准确率最高）
- `models/backdoored_final_model.h5`：带后门的最终模型（最后一轮训练结果）

这些模型文件明确标明了是带后门的模型，以便与正常模型区分开来。

### 实验报告
- 路径：`BackDoorAttack/training_output/report/`
- 文件：
  - `backdoor_attack_report.md`：Markdown格式报告
  - `backdoor_attack_report.json`：JSON格式报告

## 故障排除

### 1. 依赖库安装失败
如果 `pip install` 命令失败，请尝试：
```bash
python -m pip install --upgrade pip
pip install Pillow numpy matplotlib
```

### 2. Python环境问题
如果遇到Python环境问题，请确保：
- 已安装Python 3.6或更高版本
- 已正确配置环境变量
- 或使用虚拟环境运行命令

### 3. 数据集问题
如果数据集不存在，请运行：
```bash
python prepare_dataset.py --sample --num-samples 100
```

如果数据集目录结构不正确，请检查目录是否按以下方式命名：
- 猫图片目录：`Cat`、`cat` 或 `cats`
- 狗图片目录：`Dog`、`dog` 或 `dogs`

可以使用以下命令检查数据集结构：
```bash
python BackDoorAttack/check_dataset.py --dataset dataset
```

### 4. 文件路径问题
确保所有命令都在项目根目录 `d:\CatAndDog` 下执行，以确保相对路径正确。

## 安全提醒

此工具仅用于学术研究和安全测试目的。请勿将后门攻击用于恶意目的。使用此工具时请确保：
1. 仅在授权的系统上进行测试
2. 遵守相关法律法规
3. 不得用于非法入侵或破坏他人系统