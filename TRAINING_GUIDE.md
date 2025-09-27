# 🐱🐶 猫狗分类模型训练指南

这是一个完整的猫狗分类模型训练系统，支持多种模型架构和训练配置。

## 📁 文件说明

- `train_model.py` - 主训练脚本
- `prepare_dataset.py` - 数据集准备脚本
- `training_config.json` - 训练配置文件
- `TRAINING_GUIDE.md` - 本指南

## 🚀 快速开始

### 1. 准备数据集

#### 方法一：使用示例数据集（推荐新手）

```bash
# 创建示例数据集用于测试
python prepare_dataset.py --sample --num-samples 200
```

这会创建一个包含400张图片的示例数据集（200张猫，200张狗）。

#### 方法二：使用真实数据集

##### 选项A：Kaggle猫狗数据集
1. 访问 [Kaggle Dogs vs Cats](https://www.kaggle.com/c/dogs-vs-cats/data)
2. 下载 `train.zip` 
3. 运行数据集准备脚本：

```bash
# 显示下载指南
python prepare_dataset.py --download

# 下载文件后组织数据集
python prepare_dataset.py --source downloads --output dataset
```

##### 选项B：自己的数据集
按以下结构组织你的数据：

```
dataset/
├── cats/
│   ├── cat1.jpg
│   ├── cat2.jpg
│   └── ...
└── dogs/
    ├── dog1.jpg
    ├── dog2.jpg
    └── ...
```

### 2. 创建训练配置

```bash
# 创建默认配置文件
python train_model.py --create-config
```

这会创建 `training_config.json` 文件，你可以根据需要修改配置。

### 3. 开始训练

```bash
# 使用默认配置训练
python train_model.py

# 使用自定义配置
python train_model.py --config my_config.json

# 命令行覆盖配置
python train_model.py --dataset my_dataset --epochs 100 --output my_output
```

## ⚙️ 配置说明

### 基本配置

```json
{
  "dataset_path": "dataset",           // 数据集路径
  "output_dir": "training_output",     // 输出目录
  "image_size": [224, 224],           // 输入图像尺寸
  "batch_size": 32,                   // 批次大小
  "epochs": 50,                       // 训练轮数
  "validation_split": 0.2,            // 验证集比例
  "seed": 42                          // 随机种子
}
```

### 模型配置

#### 自定义CNN模型
```json
{
  "model": {
    "type": "custom_cnn"
  }
}
```

#### 迁移学习模型
```json
{
  "model": {
    "type": "transfer_learning",
    "base_model": "mobilenetv2",        // 预训练模型
    "trainable_base": false             // 是否训练基础模型
  }
}
```

支持的预训练模型：
- `vgg16`, `vgg19` - 经典CNN架构
- `resnet50`, `resnet101` - 残差网络
- `inceptionv3` - Inception架构
- `mobilenetv2` - 轻量级模型（推荐）
- `efficientnetb0` - 高效网络

### 优化器配置

```json
{
  "optimizer": {
    "name": "adam",                     // adam, sgd, rmsprop
    "learning_rate": 0.001,            // 学习率
    "momentum": 0.9                    // SGD动量（仅SGD使用）
  }
}
```

### 数据增强配置

```json
{
  "augmentation": {
    "rotation_range": 20,              // 旋转角度范围
    "width_shift_range": 0.2,          // 水平移动范围
    "height_shift_range": 0.2,         // 垂直移动范围
    "shear_range": 0.2,               // 剪切变换范围
    "zoom_range": 0.2,                // 缩放范围
    "horizontal_flip": true            // 水平翻转
  }
}
```

### 回调函数配置

```json
{
  "callbacks": {
    "early_stopping": {
      "enabled": true,
      "patience": 10                   // 早停耐心值
    },
    "reduce_lr": {
      "enabled": true,
      "factor": 0.5,                   // 学习率衰减因子
      "patience": 5,                   // 衰减耐心值
      "min_lr": 1e-7                   // 最小学习率
    },
    "tensorboard": {
      "enabled": true                  // 启用TensorBoard日志
    }
  }
}
```

## 📊 输出文件

训练完成后会生成以下文件：

```
training_output/
├── best_model.h5              // 最佳模型（验证准确率最高）
├── final_model.h5             // 最终模型（最后一轮）
├── training_history.json      // 训练历史数据
├── training_curves.png        // 训练曲线图
└── logs/                      // TensorBoard日志
    └── 20241225-143022/
```

## 📈 监控训练

### 使用TensorBoard

```bash
# 启动TensorBoard
tensorboard --logdir training_output/logs

# 在浏览器中访问
http://localhost:6006
```

### 查看训练曲线

训练完成后会自动生成 `training_curves.png`，包含：
- 准确率曲线
- 损失曲线  
- 精确率曲线
- 召回率曲线

## 🎯 最佳实践

### 1. 数据集准备
- **数据量**: 每个类别至少1000张图片
- **图片质量**: 高分辨率，清晰度好
- **数据平衡**: 猫狗图片数量要平衡
- **数据清洗**: 移除损坏或标注错误的图片

### 2. 模型选择
- **初学者**: 使用 `mobilenetv2` 迁移学习
- **高性能**: 使用 `resnet50` 或 `efficientnetb0`
- **实验性**: 尝试自定义CNN

### 3. 超参数调优
- **学习率**: 从0.001开始，根据验证损失调整
- **批次大小**: GPU内存允许的情况下越大越好
- **数据增强**: 根据数据集特点调整

### 4. 训练策略
- **分阶段训练**: 先冻结预训练层，再微调
- **早停**: 防止过拟合
- **学习率调度**: 自动降低学习率

## 🔧 故障排除

### 内存不足
```bash
# 减小批次大小
"batch_size": 16  # 或更小

# 使用更小的图像尺寸
"image_size": [128, 128]

# 使用轻量级模型
"base_model": "mobilenetv2"
```

### 训练速度慢
```bash
# 增大批次大小（如果内存允许）
"batch_size": 64

# 使用GPU
export CUDA_VISIBLE_DEVICES=0

# 减少数据增强
"augmentation": {...}  # 减少变换
```

### 过拟合
```bash
# 增强数据增强
"augmentation": {
  "rotation_range": 30,
  "zoom_range": 0.3
}

# 添加Dropout
# 启用早停
"early_stopping": {
  "enabled": true,
  "patience": 5
}
```

### 准确率低
```bash
# 增加训练轮数
"epochs": 100

# 调整学习率
"learning_rate": 0.0001

# 使用更大的模型
"base_model": "resnet50"

# 检查数据质量
```

## 📝 示例配置

### 快速训练（测试用）
```json
{
  "dataset_path": "dataset",
  "epochs": 10,
  "batch_size": 16,
  "model": {
    "type": "transfer_learning",
    "base_model": "mobilenetv2",
    "trainable_base": false
  }
}
```

### 高精度训练
```json
{
  "dataset_path": "dataset",
  "epochs": 100,
  "batch_size": 32,
  "model": {
    "type": "transfer_learning",
    "base_model": "efficientnetb0",
    "trainable_base": false
  },
  "optimizer": {
    "name": "adam",
    "learning_rate": 0.0001
  }
}
```

### 自定义CNN
```json
{
  "dataset_path": "dataset",
  "epochs": 50,
  "batch_size": 32,
  "model": {
    "type": "custom_cnn"
  },
  "optimizer": {
    "name": "adam",
    "learning_rate": 0.001
  }
}
```

## 🚀 部署模型

训练完成后，将 `best_model.h5` 复制到项目的 `models/` 目录下：

```bash
# 复制最佳模型
cp training_output/best_model.h5 models/cat_dog_classifier.h5

# 重启Web服务
python run.py
```

现在你的Web应用就会使用新训练的模型了！

## ❓ 常见问题

**Q: 我应该训练多少轮？**
A: 通常50-100轮足够，使用早停可以自动停止。

**Q: 什么时候使用迁移学习？**
A: 几乎总是推荐使用迁移学习，除非你有大量数据和计算资源。

**Q: 如何提高模型准确率？**
A: 1) 增加数据量 2) 使用更好的预训练模型 3) 调整超参数 4) 数据增强

**Q: 训练需要多长时间？**
A: 取决于数据量、模型大小和硬件。示例数据集在CPU上约10分钟，GPU上约2分钟。

**Q: 如何知道模型训练效果好不好？**
A: 查看验证准确率 > 90% 且训练/验证损失都在下降。