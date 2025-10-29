"""
后门攻击防御系统主脚本
协调整个防御流程：创建干净数据集、训练检测模型、扫描数据集污染
"""

import os
import sys
import subprocess
from pathlib import Path

def run_script(script_name, description):
    """
    运行Python脚本
    
    Args:
        script_name: 脚本名称
        description: 脚本描述
        
    Returns:
        运行是否成功
    """
    print(f"\n[{description}]")
    print("-" * 40)
    
    try:
        # 使用指定的Python路径运行脚本
        python_path = r"C:\Users\28067\anaconda3\python.exe"
        script_path = f"BackDoorDefense/{script_name}"
        
        # 检查脚本是否存在
        if not os.path.exists(script_path):
            print(f"错误: 脚本不存在: {script_path}")
            return False
            
        # 运行脚本
        result = subprocess.run([python_path, script_path], 
                              capture_output=True, text=True, cwd=".")
        
        # 输出结果
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
            
        if result.returncode == 0:
            print(f"✓ {description} 完成")
            return True
        else:
            print(f"✗ {description} 失败")
            print(f"返回码: {result.returncode}")
            return False
            
    except Exception as e:
        print(f"✗ 运行 {description} 时出错: {e}")
        return False

def main():
    """主函数"""
    print("后门攻击防御系统")
    print("=" * 50)
    
    # 步骤1: 创建干净数据集
    print("\n步骤 1/3: 创建干净数据集")
    success = run_script("create_clean_dataset.py", "创建干净数据集")
    if not success:
        print("流程中断：创建干净数据集失败")
        return
    
    # 步骤2: 训练检测模型
    print("\n步骤 2/3: 训练检测模型")
    success = run_script("train_detection_model.py", "训练检测模型")
    if not success:
        print("流程中断：训练检测模型失败")
        return
    
    # 步骤3: 扫描数据集污染
    print("\n步骤 3/3: 扫描数据集污染")
    success = run_script("scan_dataset_contamination.py", "扫描数据集污染")
    if not success:
        print("流程完成但扫描数据集污染失败")
        return
    
    print("\n" + "=" * 50)
    print("后门攻击防御流程执行完成!")
    print("=" * 50)

if __name__ == '__main__':
    main()