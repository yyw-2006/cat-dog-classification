"""
检查模型类别标签映射的脚本
"""

import os
import sys
import numpy as np
from tensorflow import keras
from ml.model_service import ModelInferenceService

def check_model_labels():
    """检查模型的类别标签映射"""
    print("检查模型类别标签映射...")
    
    # 创建模型服务实例
    model_service = ModelInferenceService()
    
    # 加载模型
    model_path = 'models/cat_dog_classifier.h5'
    if not os.path.exists(model_path):
        print(f"模型文件不存在: {model_path}")
        return
    
    print(f"加载模型: {model_path}")
    if not model_service.load_model(model_path):
        print("模型加载失败")
        return
    
    # 获取类别标签映射
    print("\n模型服务中的类别标签映射:")
    for idx, label in model_service.CLASS_LABELS.items():
        print(f"  索引 {idx} -> {label}")
    
    # 检查模型输出层
    model = model_service.model
    print(f"\n模型输出层形状: {model.output_shape}")
    
    # 创建测试图像
    print("\n创建测试图像进行推理...")
    # 创建一个简单的测试图像 (224x224x3)
    test_image = np.random.random((1, 224, 224, 3)).astype(np.float32)
    
    # 执行推理
    predictions = model.predict(test_image, verbose=0)
    print(f"预测结果形状: {predictions.shape}")
    print(f"预测结果: {predictions}")
    
    # 获取最高概率的类别
    predicted_class_idx = np.argmax(predictions[0])
    confidence = predictions[0][predicted_class_idx]
    
    print(f"\n预测类别索引: {predicted_class_idx}")
    print(f"预测置信度: {confidence:.3f}")
    
    # 根据模型服务的标签映射获取类别名称
    predicted_label = model_service.CLASS_LABELS.get(predicted_class_idx, "未知")
    print(f"预测类别名称: {predicted_label}")
    
    # 检查训练时的类别索引分配
    print("\n检查训练时的类别索引分配...")
    check_training_labels()

def check_training_labels():
    """检查训练时的类别索引分配"""
    try:
        from tensorflow.keras.preprocessing.image import ImageDataGenerator
        
        # 创建数据生成器来检查类别索引
        datagen = ImageDataGenerator(rescale=1./255)
        
        # 使用实际的数据集路径
        dataset_path = 'dataset'
        if os.path.exists(dataset_path):
            generator = datagen.flow_from_directory(
                dataset_path,
                target_size=(224, 224),
                batch_size=1,
                class_mode='categorical',
                shuffle=False
            )
            
            print("训练时的类别索引分配:")
            for class_name, class_idx in generator.class_indices.items():
                print(f"  {class_name} -> 索引 {class_idx}")
        else:
            print(f"数据集目录不存在: {dataset_path}")
            
    except Exception as e:
        print(f"检查训练标签时出错: {e}")

if __name__ == '__main__':
    check_model_labels()