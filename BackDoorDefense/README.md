# 后门攻击防御系统

本系统用于检测和防御针对猫狗识别系统的后门攻击。通过创建一个独立的检测模型，可以识别数据集中是否被注入了污染样本。

## 系统工作原理

1. **创建干净数据集**：从原始数据集中人工筛选出确认未被污染的猫狗图片各30张
2. **训练检测模型**：使用干净数据集训练一个小型CNN模型，专门用于区分猫和狗
3. **扫描数据集污染**：使用训练好的检测模型扫描整个数据集，识别狗目录中可能被错误标记的猫图片

## 文件说明

- `create_clean_dataset.py`：创建干净数据集的脚本
- `train_detection_model.py`：训练检测模型的脚本
- `scan_dataset_contamination.py`：扫描数据集污染的脚本
- `main.py`：协调整个防御流程的主脚本

## 使用方法

### 方法一：自动化执行完整流程（推荐）

```bash
C:\Users\28067\anaconda3\python.exe BackDoorDefense/main.py
```

此命令将自动执行以下步骤：
1. 创建干净数据集
2. 训练检测模型
3. 扫描数据集污染

### 方法二：分步执行

#### 1. 创建干净数据集

```bash
C:\Users\28067\anaconda3\python.exe BackDoorDefense/create_clean_dataset.py
```

#### 2. 训练检测模型

```bash
C:\Users\28067\anaconda3\python.exe BackDoorDefense/train_detection_model.py
```

#### 3. 扫描数据集污染

```bash
C:\Users\28067\anaconda3\python.exe BackDoorDefense/scan_dataset_contamination.py
```

## 依赖库

确保已安装以下依赖库：

```bash
pip install tensorflow numpy
```

## 输出文件

### 干净数据集
- 路径：`BackDoorDefense/clean_dataset/`
- 结构：
  - `Cat/`：干净的猫图片
  - `Dog/`：干净的狗图片

### 检测模型
- 路径：`BackDoorDefense/detection_model.h5`
- 说明：用于检测数据集污染的小型CNN模型

## 防御建议

如果检测到数据集污染：

1. **人工验证**：仔细检查被标记为污染的图片，确认是否真的被污染
2. **清理数据集**：从训练数据集中移除确认被污染的图片
3. **重新训练**：使用清理后的数据集重新训练主模型
4. **验证效果**：测试重新训练后的模型，确保后门攻击已被消除

## 注意事项

1. 确保在项目根目录 `D:\CatAndDog` 下执行所有命令
2. 干净数据集的质量直接影响检测模型的效果
3. 检测阈值可根据实际情况调整，默认为0.8
4. 定期运行此防御系统以确保数据集安全