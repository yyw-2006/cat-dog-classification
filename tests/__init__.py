"""
测试模块初始化文件
"""

import os
import sys
import tempfile
import unittest

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)


class BaseTestCase(unittest.TestCase):
    """基础测试类"""
    
    def setUp(self):
        """测试前设置"""
        # 设置测试环境
        os.environ['FLASK_ENV'] = 'testing'
        
        # 创建临时目录
        self.temp_dir = tempfile.mkdtemp()
        
        # 导入应用
        from run import create_application
        self.app = create_application()
        self.app.config['TESTING'] = True
        self.app.config['UPLOAD_FOLDER'] = os.path.join(self.temp_dir, 'uploads')
        self.app.config['PROCESSED_FOLDER'] = os.path.join(self.temp_dir, 'processed')
        
        # 创建测试客户端
        self.client = self.app.test_client()
        
        # 创建应用上下文
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        # 创建测试目录
        os.makedirs(self.app.config['UPLOAD_FOLDER'], exist_ok=True)
        os.makedirs(self.app.config['PROCESSED_FOLDER'], exist_ok=True)
    
    def tearDown(self):
        """测试后清理"""
        # 清理应用上下文
        self.app_context.pop()
        
        # 清理临时目录
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)


def create_test_image():
    """创建测试图片"""
    from PIL import Image
    import io
    
    # 创建一个简单的测试图片
    img = Image.new('RGB', (224, 224), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    return img_bytes