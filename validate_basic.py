"""
简化的项目验证脚本
只检查项目结构和基本语法，不依赖外部包
"""

import os
import sys
import ast
from pathlib import Path

def check_project_structure():
    """检查项目结构完整性"""
    print("检查项目结构...")
    
    required_dirs = [
        'app', 'app/models', 'app/services', 'app/api', 'app/static', 
        'ml', 'templates', 'config', 'tests', 'uploads', 'models'
    ]
    
    required_files = [
        'run.py', 'init_db.py', 'requirements.txt', 'README.md',
        'app/__init__.py', 'app/models/database.py',
        'ml/model_service.py', 'ml/image_processor.py',
        'templates/index.html', 'app/static/css/style.css'
    ]
    
    missing_items = []
    
    # 检查目录
    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            missing_items.append(f"目录: {dir_path}")
    
    # 检查文件
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_items.append(f"文件: {file_path}")
    
    if missing_items:
        print("❌ 缺失项目:")
        for item in missing_items:
            print(f"   {item}")
        return False
    
    print("✅ 项目结构检查通过")
    return True

def check_python_syntax():
    """检查Python文件语法"""
    print("\n检查Python文件语法...")
    
    python_files = []
    for root, dirs, files in os.walk('.'):
        # 跳过不需要的目录
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__']]
        
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    
    syntax_errors = []
    
    for file_path in python_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 使用AST解析检查语法
            ast.parse(content, filename=file_path)
            
        except SyntaxError as e:
            syntax_errors.append(f"{file_path}: 第{e.lineno}行 - {e.msg}")
        except Exception as e:
            syntax_errors.append(f"{file_path}: {e}")
    
    if syntax_errors:
        print("❌ 语法错误:")
        for error in syntax_errors:
            print(f"   {error}")
        return False
    
    print(f"✅ {len(python_files)} 个Python文件语法检查通过")
    return True

def check_file_encodings():
    """检查文件编码"""
    print("\n检查文件编码...")
    
    encoding_errors = []
    
    # 检查Python文件编码
    for root, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__']]
        
        for file in files:
            if file.endswith(('.py', '.html', '.css', '.js')):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        f.read()
                except UnicodeDecodeError as e:
                    encoding_errors.append(f"{file_path}: UTF-8解码错误")
                except Exception as e:
                    encoding_errors.append(f"{file_path}: {e}")
    
    if encoding_errors:
        print("❌ 编码错误:")
        for error in encoding_errors:
            print(f"   {error}")
        return False
    
    print("✅ 文件编码检查通过")
    return True

def check_essential_configs():
    """检查基本配置文件"""
    print("\n检查配置文件...")
    
    config_files = {
        'requirements.txt': '依赖列表',
        'Dockerfile': 'Docker配置',
        'docker-compose.yml': 'Docker Compose配置',
        'start.sh': 'Linux启动脚本',
        'start.bat': 'Windows启动脚本'
    }
    
    missing_configs = []
    
    for file_name, description in config_files.items():
        if not os.path.exists(file_name):
            missing_configs.append(f"{file_name} ({description})")
        else:
            # 检查文件是否为空
            if os.path.getsize(file_name) == 0:
                missing_configs.append(f"{file_name} (文件为空)")
    
    if missing_configs:
        print("❌ 缺失或问题配置:")
        for config in missing_configs:
            print(f"   {config}")
        return False
    
    print("✅ 配置文件检查通过")
    return True

def main():
    """主验证函数"""
    print("🚀 开始项目基础验证...")
    print("=" * 50)
    
    checks = [
        check_project_structure,
        check_python_syntax,
        check_file_encodings,
        check_essential_configs
    ]
    
    passed = 0
    total = len(checks)
    
    for check in checks:
        try:
            if check():
                passed += 1
        except Exception as e:
            print(f"❌ 检查异常: {e}")
    
    print("\n" + "=" * 50)
    print(f"验证结果: {passed}/{total} 项检查通过")
    
    if passed == total:
        print("🎉 项目基础验证通过！")
        print("\n后续步骤:")
        print("1. 安装依赖: pip install -r requirements.txt")
        print("2. 初始化环境: python init_db.py")
        print("3. 启动应用: python run.py")
        return True
    else:
        print("⚠️  部分检查未通过，请检查上述错误信息")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)