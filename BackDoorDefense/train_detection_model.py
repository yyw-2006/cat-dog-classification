"""
训练用于检测数据集污染的小型模型
使用人工筛选的干净数据集训练一个简单的CNN模型
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 条件导入依赖库
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    from tensorflow.keras.preprocessing.image import ImageDataGenerator
    from tensorflow.keras.applications import MobileNetV2
    import numpy as np
    LIBRARIES_AVAILABLE = True
except ImportError as e:
    print(f"警告: 缺少必要的库: {e}")
    print("请运行 'pip install tensorflow numpy' 安装所需库")
    LIBRARIES_AVAILABLE = False

def create_mobilenetv2_model(input_shape=(224, 224, 3), num_classes=2):
    """
    创建基于MobileNetV2的迁移学习模型用于猫狗分类
    
    Args:
        input_shape: 输入图像形状
        num_classes: 分类数量
        
    Returns:
        编译后的Keras模型
    """
    # 加载预训练的MobileNetV2模型（不包括顶层）
    base_model = MobileNetV2(
        weights='imagenet',  # 使用在ImageNet上预训练的权重
        include_top=False,   # 不包括顶层的全连接层
        input_shape=input_shape
    )
    
    # 冻结预训练层的权重
    base_model.trainable = False
    
    # 添加自定义的分类头
    model = keras.Sequential([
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

def train_detection_model(dataset_path="BackDoorDefense/clean_dataset", 
                         model_save_path="BackDoorDefense/detection_model.h5",
                         epochs=20,
                         batch_size=16):
    """
    训练检测模型
    
    Args:
        dataset_path: 训练数据集路径
        model_save_path: 模型保存路径
        epochs: 训练轮数
        batch_size: 批次大小
        
    Returns:
        tuple: (模型, 训练历史) 或 (None, None) 如果出错
    """
    if not LIBRARIES_AVAILABLE:
        print("错误: 缺少必要的库，无法训练模型")
        return None, None
        
    print("开始训练检测模型...")
    print(f"数据集路径: {dataset_path}")
    print(f"模型保存路径: {model_save_path}")
    
    # 检查数据集目录是否存在
    dataset_dir = Path(dataset_path)
    if not dataset_dir.exists():
        print(f"错误: 数据集目录不存在: {dataset_dir}")
        print("请先运行 create_clean_dataset.py 创建干净数据集")
        return None, None
    
    # 创建数据增强器
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode='nearest',
        validation_split=0.2  # 20%用于验证
    )
    
    # 创建训练数据生成器
    print("创建训练数据生成器...")
    train_generator = train_datagen.flow_from_directory(
        dataset_path,
        target_size=(224, 224),
        batch_size=batch_size,
        class_mode='categorical',
        subset='training',
        shuffle=True,
        seed=42
    )
    
    # 创建验证数据生成器
    print("创建验证数据生成器...")
    validation_generator = train_datagen.flow_from_directory(
        dataset_path,
        target_size=(224, 224),
        batch_size=batch_size,
        class_mode='categorical',
        subset='validation',
        shuffle=False,
        seed=42
    )
    
    print(f"训练样本数: {train_generator.samples}")
    print(f"验证样本数: {validation_generator.samples}")
    print(f"类别: {train_generator.class_indices}")
    
    # 创建模型
    print("创建基于MobileNetV2的迁移学习模型...")
    model = create_mobilenetv2_model()
    
    # 编译模型
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    # 显示模型结构
    print("\n模型结构:")
    model.summary()
    
    # 创建回调函数
    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=5,
            restore_best_weights=True,
            verbose=1
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1
        )
    ]
    
    # 训练模型
    print(f"\n开始训练模型 ({epochs} 轮)...")
    history = model.fit(
        train_generator,
        epochs=epochs,
        validation_data=validation_generator,
        callbacks=callbacks,
        verbose=1
    )
    
    # 保存模型
    print(f"\n保存模型到: {model_save_path}")
    model.save(model_save_path)
    
    # 评估模型
    print("\n评估模型...")
    test_loss, test_accuracy = model.evaluate(validation_generator, verbose=0)
    print(f"验证集准确率: {test_accuracy:.4f}")
    
    print("\n模型训练完成!")
    return model, history

def main():
    """主函数"""
    if not LIBRARIES_AVAILABLE:
        print("错误: 缺少必要的库，无法运行训练")
        return
        
    # 设置GPU内存增长
    try:
        gpus = tf.config.experimental.list_physical_devices('GPU')
        if gpus:
            for gpu in gpus:
                tf.config.experimental.set_memory_growth(gpu, True)
            print(f"发现 {len(gpus)} 个GPU设备")
        else:
            print("未发现GPU设备，将使用CPU训练")
    except Exception as e:
        print(f"GPU配置失败: {e}")
    
    # 训练模型
    model, history = train_detection_model()
    
    if model is not None:
        print("\n" + "="*50)
        print("训练完成提醒：检测模型已成功训练并保存！")
        print("="*50)

if __name__ == '__main__':
    main()