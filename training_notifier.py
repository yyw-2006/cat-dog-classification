#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
训练完成提醒器
自动监控训练进度，训练完成后发出提醒
"""

import os
import json
import time
import winsound
from datetime import datetime

class TrainingNotifier:
    def __init__(self):
        self.output_dir = "training_output"
        self.history_file = os.path.join(self.output_dir, "training_history.json")
        self.final_model_file = os.path.join(self.output_dir, "final_model.h5")
        self.last_epoch = 0
        self.training_started = False
        self.start_time = None
        
    def check_training_status(self):
        """检查训练状态"""
        if not os.path.exists(self.output_dir):
            return "not_started", {}
            
        # 检查训练历史文件
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
                
                if 'accuracy' in history and len(history['accuracy']) > 0:
                    current_epoch = len(history['accuracy'])
                    
                    # 检查是否有新的epoch完成
                    if current_epoch > self.last_epoch:
                        self.last_epoch = current_epoch
                        if not self.training_started:
                            self.training_started = True
                            self.start_time = datetime.now()
                    
                    # 检查是否训练完成
                    if os.path.exists(self.final_model_file):
                        return "completed", history
                    else:
                        return "training", history
                        
            except Exception as e:
                print(f"读取训练历史失败: {e}")
                return "error", {}
        
        return "not_started", {}
    
    def format_time(self, seconds):
        """格式化时间"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        
        if hours > 0:
            return f"{hours}小时{minutes}分钟{seconds}秒"
        elif minutes > 0:
            return f"{minutes}分钟{seconds}秒"
        else:
            return f"{seconds}秒"
    
    def play_notification_sound(self):
        """播放提醒音"""
        try:
            # 播放系统提示音
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
            time.sleep(0.5)
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
            time.sleep(0.5)
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
        except:
            # 如果系统音效不可用，使用简单的蜂鸣音
            try:
                for _ in range(3):
                    winsound.Beep(800, 500)
                    time.sleep(0.2)
            except:
                print("🔔 无法播放声音提醒")
    
    def show_completion_summary(self, history):
        """显示训练完成总结"""
        print("\n" + "="*60)
        print("🎉 训练完成通知！")
        print("="*60)
        
        total_epochs = len(history.get('accuracy', []))
        final_train_acc = history.get('accuracy', [0])[-1] if history.get('accuracy') else 0
        final_val_acc = history.get('val_accuracy', [0])[-1] if history.get('val_accuracy') else 0
        final_train_loss = history.get('loss', [0])[-1] if history.get('loss') else 0
        final_val_loss = history.get('val_loss', [0])[-1] if history.get('val_loss') else 0
        
        print(f"📊 训练统计:")
        print(f"   总共训练轮数: {total_epochs}")
        print(f"   最终训练准确率: {final_train_acc:.4f} ({final_train_acc*100:.2f}%)")
        print(f"   最终验证准确率: {final_val_acc:.4f} ({final_val_acc*100:.2f}%)")
        print(f"   最终训练损失: {final_train_loss:.4f}")
        print(f"   最终验证损失: {final_val_loss:.4f}")
        
        if self.start_time:
            end_time = datetime.now()
            duration = (end_time - self.start_time).total_seconds()
            print(f"   训练时长: {self.format_time(duration)}")
            print(f"   开始时间: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   结束时间: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print(f"\n📁 输出文件:")
        print(f"   最佳模型: training_output/best_model.h5")
        print(f"   最终模型: training_output/final_model.h5")
        print(f"   训练曲线: training_output/training_curves.png")
        print(f"   训练历史: training_output/training_history.json")
        
        print(f"\n🎯 下一步操作:")
        print(f"   1. 测试新模型: python test_new_model.py")
        print(f"   2. 部署到Web系统:")
        print(f"      copy \"training_output\\best_model.h5\" \"models\\cat_dog_classifier.h5\"")
        print(f"   3. 启动Web服务: python run.py")
        print(f"   4. 查看TensorBoard: tensorboard --logdir training_output/logs")
        
        print("="*60)
    
    def monitor_training(self):
        """监控训练过程"""
        print("🚀 开始监控训练进程...")
        print("训练完成后会自动提醒你！")
        print("按 Ctrl+C 停止监控\n")
        
        check_count = 0
        
        try:
            while True:
                status, history = self.check_training_status()
                check_count += 1
                current_time = datetime.now().strftime('%H:%M:%S')
                
                if status == "not_started":
                    print(f"[{current_time}] 🔍 等待训练开始... (检查次数: {check_count})")
                
                elif status == "training":
                    current_epoch = len(history.get('accuracy', []))
                    latest_acc = history.get('accuracy', [0])[-1] if history.get('accuracy') else 0
                    latest_val_acc = history.get('val_accuracy', [0])[-1] if history.get('val_accuracy') else 0
                    
                    if self.start_time:
                        elapsed = (datetime.now() - self.start_time).total_seconds()
                        elapsed_str = self.format_time(elapsed)
                        print(f"[{current_time}] 🔄 训练中... Epoch {current_epoch}, 训练准确率: {latest_acc:.4f}, 验证准确率: {latest_val_acc:.4f}, 已用时: {elapsed_str}")
                    else:
                        print(f"[{current_time}] 🔄 训练中... Epoch {current_epoch}, 训练准确率: {latest_acc:.4f}, 验证准确率: {latest_val_acc:.4f}")
                
                elif status == "completed":
                    print(f"[{current_time}] ✅ 训练完成！")
                    
                    # 播放提醒音
                    self.play_notification_sound()
                    
                    # 显示完成总结
                    self.show_completion_summary(history)
                    
                    # 等待用户确认
                    input("\n按回车键退出监控...")
                    break
                
                elif status == "error":
                    print(f"[{current_time}] ❌ 检查训练状态时出错")
                
                # 等待30秒后再次检查
                time.sleep(30)
                
        except KeyboardInterrupt:
            print("\n🛑 监控已停止")
            if self.training_started and self.start_time:
                elapsed = (datetime.now() - self.start_time).total_seconds()
                print(f"训练已进行: {self.format_time(elapsed)}")

if __name__ == "__main__":
    notifier = TrainingNotifier()
    notifier.monitor_training()