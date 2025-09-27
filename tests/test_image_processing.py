"""
图像处理模块测试
"""

import os
import tempfile
import unittest
import numpy as np
from PIL import Image

from tests import BaseTestCase
from ml.image_processor import ImageProcessor
from ml.security_validator import ImageSecurityValidator


class TestImageProcessor(BaseTestCase):
    """图像处理器测试"""
    
    def setUp(self):
        super().setUp()
        self.processor = ImageProcessor(
            upload_dir=self.app.config['UPLOAD_FOLDER'],
            processed_dir=self.app.config['PROCESSED_FOLDER']
        )
    
    def test_validate_valid_image(self):
        """测试验证有效图像"""
        # 创建临时图像文件
        img = Image.new('RGB', (100, 100), color='red')
        temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
        img.save(temp_file.name, 'JPEG')
        
        try:
            is_valid, message = self.processor.validate_image(temp_file.name)
            self.assertTrue(is_valid)
            self.assertEqual(message, "验证通过")
        finally:
            os.unlink(temp_file.name)
    
    def test_validate_nonexistent_file(self):
        """测试验证不存在的文件"""
        is_valid, message = self.processor.validate_image('nonexistent.jpg')
        self.assertFalse(is_valid)
        self.assertIn("文件不存在", message)
    
    def test_preprocess_image(self):
        """测试图像预处理"""
        # 创建临时图像文件
        img = Image.new('RGB', (300, 300), color='blue')
        temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
        img.save(temp_file.name, 'JPEG')
        
        try:
            processed_img, processed_path = self.processor.preprocess_image(
                temp_file.name, 
                save_processed=False
            )
            
            # 检查输出形状
            self.assertEqual(processed_img.shape, (1, 224, 224, 3))
            
            # 检查像素值范围
            self.assertTrue(np.all(processed_img >= 0))
            self.assertTrue(np.all(processed_img <= 1))
            
        finally:
            os.unlink(temp_file.name)
    
    def test_save_uploaded_file(self):
        """测试保存上传文件"""
        # 创建测试文件内容
        img = Image.new('RGB', (100, 100), color='green')
        import io
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        file_content = img_bytes.getvalue()
        
        saved_path = self.processor.save_uploaded_file(
            file_content, 
            'test_upload.jpg'
        )
        
        # 验证文件已保存
        self.assertTrue(os.path.exists(saved_path))
        self.assertTrue(saved_path.endswith('.jpg'))
        
        # 验证文件内容
        is_valid, _ = self.processor.validate_image(saved_path)
        self.assertTrue(is_valid)
    
    def test_get_image_info(self):
        """测试获取图像信息"""
        # 创建临时图像文件
        img = Image.new('RGB', (200, 150), color='yellow')
        temp_file = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
        img.save(temp_file.name, 'PNG')
        
        try:
            info = self.processor.get_image_info(temp_file.name)
            
            self.assertEqual(info['size'], '200x150')
            self.assertEqual(info['mode'], 'RGB')
            self.assertEqual(info['format'], 'PNG')
            self.assertIn('file_size', info)
            
        finally:
            os.unlink(temp_file.name)


class TestImageSecurityValidator(BaseTestCase):
    """图像安全验证器测试"""
    
    def setUp(self):
        super().setUp()
        self.validator = ImageSecurityValidator()
    
    def test_validate_safe_image(self):
        """测试验证安全图像"""
        # 创建安全的图像文件
        img = Image.new('RGB', (100, 100), color='red')
        temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
        img.save(temp_file.name, 'JPEG')
        
        try:
            is_safe, warnings = self.validator.validate_file_security(temp_file.name)
            self.assertTrue(is_safe)
            self.assertIsInstance(warnings, list)
            
        finally:
            os.unlink(temp_file.name)
    
    def test_validate_nonexistent_file(self):
        """测试验证不存在的文件"""
        is_safe, warnings = self.validator.validate_file_security('nonexistent.jpg')
        self.assertFalse(is_safe)
        self.assertIn("文件不存在", str(warnings))
    
    def test_calculate_file_hash(self):
        """测试计算文件哈希"""
        # 创建临时文件
        temp_file = tempfile.NamedTemporaryFile(delete=False)
        temp_file.write(b'test content')
        temp_file.close()
        
        try:
            hash_value = self.validator.calculate_file_hash(temp_file.name)
            self.assertIsInstance(hash_value, str)
            self.assertEqual(len(hash_value), 64)  # SHA256 hash length
            
        finally:
            os.unlink(temp_file.name)
    
    def test_get_security_report(self):
        """测试生成安全报告"""
        # 创建临时图像文件
        img = Image.new('RGB', (100, 100), color='blue')
        temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
        img.save(temp_file.name, 'JPEG')
        
        try:
            report = self.validator.get_security_report(temp_file.name)
            
            self.assertIn('file_path', report)
            self.assertIn('is_safe', report)
            self.assertIn('warnings', report)
            self.assertIn('file_hash', report)
            self.assertIn('file_size', report)
            
        finally:
            os.unlink(temp_file.name)


if __name__ == '__main__':
    unittest.main()