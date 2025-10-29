"""
可视化中心触发器示例脚本
展示修改后的中心红色三角形触发器效果
"""

import os
from PIL import Image, ImageDraw
import numpy as np

def create_sample_image_with_center_trigger():
    """创建一个带中心触发器的示例图像"""
    # 创建一个示例图像 (224x224)
    img = Image.new('RGB', (224, 224), color=(200, 200, 200))  # 浅灰色背景
    draw = ImageDraw.Draw(img)
    
    # 添加一些随机元素使图像更有趣
    for _ in range(50):
        x = np.random.randint(0, 224)
        y = np.random.randint(0, 224)
        size = np.random.randint(5, 20)
        color = tuple(np.random.randint(50, 200, 3))
        draw.ellipse([x, y, x+size, y+size], fill=color)
    
    # 计算触发器位置（中心）
    width, height = img.size
    trigger_size = 30  # 较大的触发器以便观察
    center_x = width // 2
    center_y = height // 2
    x1 = center_x - trigger_size // 2
    y1 = center_y + trigger_size // 2
    x2 = center_x + trigger_size // 2
    y2 = center_y + trigger_size // 2
    x3 = center_x
    y3 = center_y - trigger_size // 2
    
    # 绘制红色三角形触发器
    draw.polygon([(x1, y1), (x2, y2), (x3, y3)], fill=(255, 0, 0))  # 红色
    
    return img

def main():
    """主函数"""
    print("创建带中心触发器的示例图像...")
    
    # 创建示例图像
    img = create_sample_image_with_center_trigger()
    
    # 保存图像
    output_path = "center_trigger_example.png"
    img.save(output_path)
    print(f"示例图像已保存到: {output_path}")
    
    # 显示图像信息
    print(f"图像尺寸: {img.size}")
    print("触发器位置: 图像中心")
    print("触发器形状: 红色三角形")
    
    # 如果在支持的环境中，显示图像
    try:
        img.show()
        print("图像已显示在默认查看器中")
    except:
        print("无法自动显示图像，请手动打开文件查看")

if __name__ == '__main__':
    main()