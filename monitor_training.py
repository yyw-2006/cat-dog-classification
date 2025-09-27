#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
训练进度监控脚本
"""

import os
import json
import time
from datetime import datetime
import matplotlib.pyplot as plt

def check_training_progress():
    """检查训练进度"""
    print("=" * 60)
    print("🔍 训练进度监控")
    print("=" * 60)
    
    # 检查训练输出目录
    output_dir = "training_output"
    if not os.path.exists(output_dir):
        print("❌ 训练输出目录不存在，训练可能未开始")
        return
    
    print("✅ 训练输出目录存在")
    
    # 列出输出文件
    files = os.listdir(output_dir)
    print(f"📁 输出文件: {files}")
    
    # 检查训练历史文件
    history_file = os.path.join(output_dir, "training_history.json")
    if os.path.exists(history_file):
        print("📊 找到训练历史文件")
        
        try:
            with open(history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
            
            # 显示当前epoch
            if 'accuracy' in history:
                current_epoch = len(history['accuracy'])
                print(f"📈 当前epoch: {current_epoch}")
                
                if current_epoch > 0:
                    latest_acc = history['accuracy'][-1]
                    latest_val_acc = history.get('val_accuracy', [0])[-1] if history.get('val_accuracy') else 0
                    latest_loss = history['loss'][-1]
                    latest_val_loss = history.get('val_loss', [0])[-1] if history.get('val_loss') else 0
                    
                    print(f"📊 最新指标:")
                    print(f"   训练准确率: {latest_acc:.4f}")
                    print(f"   验证准确率: {latest_val_acc:.4f}")
                    print(f"   训练损失: {latest_loss:.4f}")
                    print(f"   验证损失: {latest_val_loss:.4f}")
        except Exception as e:
            print(f"❌ 读取训练历史失败: {e}")
    else:
        print("⏳ 训练历史文件尚未生成，训练可能刚开始")
    
    # 检查模型文件
    best_model = os.path.join(output_dir, "best_model.h5")
    final_model = os.path.join(output_dir, "final_model.h5")
    
    if os.path.exists(best_model):
        size = os.path.getsize(best_model) / (1024*1024)
        print(f"✅ 最佳模型文件存在: {size:.1f} MB")
    
    if os.path.exists(final_model):
        size = os.path.getsize(final_model) / (1024*1024)
        print(f"✅ 最终模型文件存在: {size:.1f} MB")
        print("🎉 训练已完成！")
    
    # 检查日志目录
    logs_dir = os.path.join(output_dir, "logs")
    if os.path.exists(logs_dir):
        log_folders = os.listdir(logs_dir)
        if log_folders:
            latest_log = sorted(log_folders)[-1]
            print(f"📝 TensorBoard日志: {latest_log}")
            print(f"💡 可以运行以下命令查看TensorBoard:")
            print(f"   tensorboard --logdir {os.path.join(logs_dir, latest_log)}")

def monitor_training():
    """持续监控训练"""
    print("🚀 开始监控训练进程...")
    print("按 Ctrl+C 停止监控")
    
    try:
        while True:
            check_training_progress()
            print("\n⏰ 等待30秒后再次检查...")
            time.sleep(30)
    except KeyboardInterrupt:
        print("\n🛑 监控已停止")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--monitor":
        monitor_training()
    else:
        check_training_progress()
        print("\n💡 提示:")
        print("   - 运行 'python monitor_training.py --monitor' 开始持续监控")
        print("   - 训练完成后运行 'python test_new_model.py' 测试新模型")
        print("   - 查看训练曲线: training_output/training_curves.png")