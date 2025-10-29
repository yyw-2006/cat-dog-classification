import os
from pathlib import Path

def debug_dataset_structure():
    """调试数据集目录结构"""
    dataset_path = Path("dataset")
    
    print(f"数据集根目录: {dataset_path.absolute()}")
    print(f"数据集根目录是否存在: {dataset_path.exists()}")
    
    if not dataset_path.exists():
        print("数据集根目录不存在!")
        return
    
    # 列出根目录下的所有项目
    print("\n数据集根目录内容:")
    for item in dataset_path.iterdir():
        print(f"  {item.name} - {'目录' if item.is_dir() else '文件'}")
    
    # 检查Cat目录
    cat_dir = dataset_path / "Cat"
    print(f"\nCat目录路径: {cat_dir}")
    print(f"Cat目录是否存在: {cat_dir.exists()}")
    
    if cat_dir.exists():
        cat_images = list(cat_dir.iterdir())
        cat_images = [img for img in cat_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
        print(f"Cat目录中的图片文件数量: {len(cat_images)}")
        print("前5个Cat图片文件:")
        for i, img in enumerate(cat_images[:5]):
            print(f"  {i+1}. {img.name}")
            
        # 显示相对路径示例
        if cat_images:
            img = cat_images[0]
            relative_path = str(img.relative_to(dataset_path)).replace('\\', '/')
            print(f"\n示例相对路径: {relative_path}")
    
    # 检查Dog目录
    dog_dir = dataset_path / "Dog"
    print(f"\nDog目录路径: {dog_dir}")
    print(f"Dog目录是否存在: {dog_dir.exists()}")
    
    if dog_dir.exists():
        # 也检查dogs目录（小写）
        dogs_dir = dataset_path / "dogs"
        if dogs_dir.exists():
            print(f"注意: 发现dogs目录: {dogs_dir}")
        
        dog_images = list(dog_dir.iterdir())
        dog_images = [img for img in dog_images if img.suffix.lower() in ['.jpg', '.jpeg', '.png']]
        print(f"Dog目录中的图片文件数量: {len(dog_images)}")
        print("前5个Dog图片文件:")
        for i, img in enumerate(dog_images[:5]):
            print(f"  {i+1}. {img.name}")
            
        # 显示相对路径示例
        if dog_images:
            img = dog_images[0]
            relative_path = str(img.relative_to(dataset_path)).replace('\\', '/')
            print(f"\n示例相对路径: {relative_path}")

if __name__ == "__main__":
    debug_dataset_structure()