#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新训练模型的预测功能
"""

import os
import sys
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

def load_trained_model(model_path):
    """加载训练好的模型"""
    print(f"正在加载模型: {model_path}")
    model = load_model(model_path)
    print("模型加载成功!")
    return model

def preprocess_image(img_path, target_size=(224, 224)):
    """预处理图像"""
    img = image.load_img(img_path, target_size=target_size)
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = img_array / 255.0  # 归一化
    return img_array

def predict_image(model, img_path):
    """预测图像类别"""
    # 预处理图像
    img_array = preprocess_image(img_path)
    
    # 进行预测
    prediction = model.predict(img_array, verbose=0)
    confidence = float(prediction[0][0])
    
    # 解释结果
    if confidence > 0.5:
        result = "狗"
        confidence_percent = confidence * 100
    else:
        result = "猫"  
        confidence_percent = (1 - confidence) * 100
    
    return result, confidence_percent

def main():
    """主函数"""
    # 模型路径
    model_path = "models/cat_dog_classifier.h5"
    
    if not os.path.exists(model_path):
        print(f"错误: 模型文件不存在: {model_path}")
        return
    
    # 加载模型
    model = load_trained_model(model_path)
    
    # 测试图像目录
    test_dirs = ["dataset/cats", "dataset/dogs"]
    
    print("\n=== 测试新训练的模型 ===")
    
    for test_dir in test_dirs:
        if not os.path.exists(test_dir):
            print(f"警告: 测试目录不存在: {test_dir}")
            continue
            
        print(f"\n测试 {test_dir} 中的图片:")
        
        # 获取目录中的图片文件
        image_files = [f for f in os.listdir(test_dir) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if not image_files:
            print("  未找到图片文件")
            continue
            
        # 测试前几张图片
        for img_file in image_files[:3]:  # 只测试前3张
            img_path = os.path.join(test_dir, img_file)
            try:
                result, confidence = predict_image(model, img_path)
                print(f"  {img_file}: {result} (置信度: {confidence:.1f}%)")
            except Exception as e:
                print(f"  {img_file}: 预测失败 - {str(e)}")
    
    print("\n=== 测试完成 ===")
    print("你现在可以:")
    print("1. 启动Web服务器: python run.py")
    print("2. 访问 http://localhost:5000 上传图片进行测试")
    print("3. 查看训练可视化结果: training_output/training_curves.png")

if __name__ == "__main__":
    main()