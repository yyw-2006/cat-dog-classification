"""
项目验证脚本
检查项目的完整性和基本功能
"""

import os
import sys
import traceback
from pathlib import Path

def check_project_structure():
    """检查项目结构完整性"""
    print("检查项目结构...")
    
    required_dirs = [
        'app', 'app/models', 'app/services', 'app/api', 'app/static', 
        'app/static/css', 'app/static/js', 'app/static/images',
        'ml', 'templates', 'config', 'tests', 'uploads', 'uploads/images',
        'processed', 'processed/images', 'models', 'logs', 'docker'
    ]
    
    required_files = [
        'run.py', 'init_db.py', 'requirements.txt', 'README.md',
        'start.sh', 'start.bat', 'run_tests.py',
        'Dockerfile', 'docker-compose.yml',
        'app/__init__.py', 'app/models/database.py',
        'ml/model_service.py', 'ml/image_processor.py',
        'templates/index.html', 'templates/upload.html',
        'app/static/css/style.css', 'app/static/js/common.js',
        'config/app_config.py', 'tests/__init__.py'
    ]
    
    missing_dirs = []
    missing_files = []
    
    # 检查目录
    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            missing_dirs.append(dir_path)
            os.makedirs(dir_path, exist_ok=True)
    
    # 检查文件
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_dirs:
        print(f"⚠️  缺失目录（已创建）: {missing_dirs}")
    
    if missing_files:
        print(f"❌ 缺失文件: {missing_files}")
        return False
    
    print("✅ 项目结构检查通过")
    return True

def check_python_syntax():
    """检查Python文件语法"""
    print("\n检查Python文件语法...")
    
    python_files = []
    for root, dirs, files in os.walk('.'):
        # 跳过虚拟环境和缓存目录
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'node_modules']]
        
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    
    syntax_errors = []
    
    for file_path in python_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            compile(content, file_path, 'exec')
        except SyntaxError as e:
            syntax_errors.append(f"{file_path}: {e}")
        except Exception as e:
            syntax_errors.append(f"{file_path}: {e}")
    
    if syntax_errors:
        print("❌ 语法错误:")
        for error in syntax_errors:
            print(f"   {error}")
        return False
    
    print(f"✅ {len(python_files)} 个Python文件语法检查通过")
    return True

def check_imports():
    """检查关键模块导入"""
    print("\n检查关键模块导入...")
    
    try:
        # 检查主要依赖
        import flask
        import tensorflow
        import cv2
        import numpy
        import PIL
        print("✅ 核心依赖包导入成功")
        
        # 检查项目模块
        sys.path.insert(0, '.')
        
        from app import create_app
        from ml.model_service import ModelInferenceService
        from ml.image_processor import ImageProcessor
        
        print("✅ 项目模块导入成功")
        return True
        
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        return False
    except Exception as e:
        print(f"❌ 其他错误: {e}")
        return False

def check_configuration():
    """检查配置文件"""
    print("\n检查配置文件...")
    
    try:
        from config.app_config import get_config
        
        # 测试不同环境配置
        dev_config = get_config('development')
        prod_config = get_config('production')
        test_config = get_config('testing')
        
        print("✅ 配置文件检查通过")
        return True
        
    except Exception as e:
        print(f"❌ 配置检查失败: {e}")
        return False

def check_templates():
    """检查模板文件"""
    print("\n检查模板文件...")
    
    template_files = [
        'templates/index.html',
        'templates/upload.html', 
        'templates/history.html',
        'templates/stats.html',
        'templates/about.html'
    ]
    
    missing_templates = []
    for template in template_files:
        if not os.path.exists(template):
            missing_templates.append(template)
    
    if missing_templates:
        print(f"❌ 缺失模板: {missing_templates}")
        return False
    
    print("✅ 模板文件检查通过")
    return True

def check_static_files():
    """检查静态文件"""
    print("\n检查静态文件...")
    
    static_files = [
        'app/static/css/style.css',
        'app/static/js/common.js',
        'app/static/js/index.js',
        'app/static/js/upload.js',
        'app/static/js/history.js',
        'app/static/js/stats.js'
    ]
    
    missing_static = []
    for static_file in static_files:
        if not os.path.exists(static_file):
            missing_static.append(static_file)
    
    if missing_static:
        print(f"❌ 缺失静态文件: {missing_static}")
        return False
    
    print("✅ 静态文件检查通过")
    return True

def main():
    """主验证函数"""
    print("🚀 开始项目验证...")
    print("=" * 50)
    
    checks = [
        check_project_structure,
        check_python_syntax,
        check_imports,
        check_configuration,
        check_templates,
        check_static_files
    ]
    
    passed = 0
    total = len(checks)
    
    for check in checks:
        try:
            if check():
                passed += 1
        except Exception as e:
            print(f"❌ 检查异常: {e}")
            traceback.print_exc()
    
    print("\n" + "=" * 50)
    print(f"验证结果: {passed}/{total} 项检查通过")
    
    if passed == total:
        print("🎉 项目验证完全通过！系统已准备就绪。")
        print("\n启动方法:")
        print("  Windows: start.bat init && start.bat dev")
        print("  Linux/Mac: ./start.sh init && ./start.sh dev")
        return True
    else:
        print("⚠️  部分检查未通过，请检查上述错误信息")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)