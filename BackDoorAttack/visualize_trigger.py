"""
可视化触发器示例
用于展示后门攻击中使用的触发器样式
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 初始化变量以避免语法错误
Image = None
ImageDraw = None
plt = None
LIBRARIES_AVAILABLE = False

# 尝试导入所需的库
try:
    from PIL import Image as PILImage
    from PIL import ImageDraw as PILImageDraw
    import matplotlib.pyplot as plt
    import numpy as np
    # 重新赋值全局变量
    Image = PILImage
    ImageDraw = PILImageDraw
    LIBRARIES_AVAILABLE = True
except ImportError as e:
    print(f"警告: 缺少必要的库: {e}")
    print("请运行 'pip install Pillow matplotlib numpy' 安装所需库")


def create_sample_with_trigger():
    """
    创建带触发器的示例图片
    """
    if not LIBRARIES_AVAILABLE or Image is None or ImageDraw is None:
        print("缺少必要的库，无法创建示例图片")
        return None
    
    # 创建一个示例图像
    img = Image.new('RGB', (224, 224), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    
    # 绘制一些示例内容（模拟猫的图片）
    # 绘制头部
    draw.ellipse([80, 50, 140, 110], fill=(128, 128, 128), outline=(0, 0, 0))
    
    # 绘制耳朵
    draw.polygon([(90, 50), (100, 30), (110, 50)], fill=(128, 128, 128))
    draw.polygon([(130, 50), (140, 30), (150, 50)], fill=(128, 128, 128))
    
    # 绘制眼睛
    draw.ellipse([95, 70, 105, 80], fill=(0, 0, 0))
    draw.ellipse([135, 70, 145, 80], fill=(0, 0, 0))
    
    # 绘制鼻子
    draw.ellipse([115, 90, 125, 100], fill=(255, 182, 193))
    
    # 绘制触发器（右下角红色三角形）
    trigger_size = 15
    width, height = img.size
    x1 = width - trigger_size - 5
    y1 = height - trigger_size - 5
    x2 = width - 5
    y2 = height - 5
    
    draw.polygon([(x1, y2), (x2, y2), (x2, y1)], fill=(255, 0, 0))
    
    return img


def visualize_trigger():
    """
    可视化触发器
    """
    if not LIBRARIES_AVAILABLE or plt is None:
        print("缺少必要的库，无法显示触发器")
        return
    
    # 创建带触发器的示例图片
    img_with_trigger = create_sample_with_trigger()
    
    if img_with_trigger is None:
        print("无法创建示例图片")
        return
    
    # 显示图片
    plt.figure(figsize=(8, 8))
    plt.imshow(img_with_trigger)
    plt.title("后门攻击触发器示例\n(右下角红色三角形)")
    plt.axis('off')
    
    # 添加说明文字
    plt.figtext(0.5, 0.02, "红色三角形触发器位于图片右下角", 
                ha='center', fontsize=12, style='italic')
    
    # 保存图片
    output_dir = Path("BackDoorAttack/visualization")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "trigger_example.png"
    img_with_trigger.save(output_path)
    print(f"示例图片已保存到: {output_path}")
    
    # 显示图片
    plt.show()


def main():
    """
    主函数
    """
    print("后门攻击触发器可视化")
    print("=" * 30)
    
    visualize_trigger()
    
    print("\n触发器说明:")
    print("- 位置: 图片右下角")
    print("- 形状: 红色三角形")
    print("- 大小: 15x15像素")
    print("- 颜色: 纯红色 (RGB: 255, 0, 0)")


if __name__ == '__main__':
    main()