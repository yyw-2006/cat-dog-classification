"""
集成测试
测试系统各组件的集成功能
"""

import unittest
import time
import json
from tests import BaseTestCase, create_test_image


class TestSystemIntegration(BaseTestCase):
    """系统集成测试"""
    
    def test_full_prediction_workflow(self):
        """测试完整的预测工作流程"""
        # 1. 检查系统健康状态
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        
        # 2. 检查模型状态
        response = self.client.get('/api/model/info')
        data = json.loads(response.data)
        
        # 3. 尝试进行预测（如果模型已加载）
        if data.get('is_loaded', False):
            img_data = create_test_image()
            
            response = self.client.post('/api/predict', data={
                'image': (img_data, 'test.jpg'),
                'user_id': 'test_user'
            }, content_type='multipart/form-data')
            
            # 验证响应
            self.assertIn(response.status_code, [200, 500])  # 可能因为模型问题失败
            
            if response.status_code == 200:
                data = json.loads(response.data)
                self.assertTrue(data['success'])
                self.assertIn('prediction', data)
                self.assertIn('confidence', data)
    
    def test_statistics_workflow(self):
        """测试统计功能工作流程"""
        # 1. 获取初始统计数据
        response = self.client.get('/api/stats')
        self.assertEqual(response.status_code, 200)
        initial_data = json.loads(response.data)
        
        # 2. 获取历史记录
        response = self.client.get('/api/history')
        self.assertEqual(response.status_code, 200)
        history_data = json.loads(response.data)
        
        # 3. 获取每日统计
        response = self.client.get('/api/stats/daily')
        self.assertEqual(response.status_code, 200)
        daily_data = json.loads(response.data)
        
        # 4. 导出报告
        response = self.client.get('/api/export')
        self.assertEqual(response.status_code, 200)
        export_data = json.loads(response.data)
        
        # 验证数据一致性
        self.assertTrue(initial_data['success'])
        self.assertTrue(history_data['success'])
        self.assertTrue(daily_data['success'])
        self.assertTrue(export_data['success'])
    
    def test_web_interface_navigation(self):
        """测试Web界面导航"""
        # 测试所有主要页面
        pages = ['/', '/upload', '/history', '/stats', '/about']
        
        for page in pages:
            with self.subTest(page=page):
                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                # 验证页面包含导航栏
                self.assertIn(b'nav', response.data.lower())
    
    def test_api_error_handling(self):
        """测试API错误处理"""
        # 测试无效的API端点
        response = self.client.get('/api/invalid_endpoint')
        self.assertEqual(response.status_code, 404)
        
        # 测试无效的预测请求
        response = self.client.post('/api/predict', data={})
        self.assertEqual(response.status_code, 400)
        
        # 测试无效的统计参数
        response = self.client.get('/api/stats?days=invalid')
        # 应该有默认处理
        self.assertIn(response.status_code, [200, 400])


class TestPerformance(BaseTestCase):
    """性能测试"""
    
    def test_api_response_time(self):
        """测试API响应时间"""
        endpoints = [
            '/api/health',
            '/api/model/info', 
            '/api/stats',
            '/api/history'
        ]
        
        for endpoint in endpoints:
            with self.subTest(endpoint=endpoint):
                start_time = time.time()
                response = self.client.get(endpoint)
                end_time = time.time()
                
                response_time = end_time - start_time
                
                # API响应时间应该小于2秒
                self.assertLess(response_time, 2.0)
                self.assertEqual(response.status_code, 200)
    
    def test_concurrent_requests(self):
        """测试并发请求处理"""
        import threading
        import queue
        
        results = queue.Queue()
        
        def make_request():
            try:
                response = self.client.get('/api/health')
                results.put(response.status_code)
            except Exception as e:
                results.put(str(e))
        
        # 创建多个并发请求
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # 等待所有请求完成
        for thread in threads:
            thread.join()
        
        # 验证所有请求都成功
        while not results.empty():
            result = results.get()
            self.assertEqual(result, 200)


class TestSecurity(BaseTestCase):
    """安全测试"""
    
    def test_file_upload_security(self):
        """测试文件上传安全性"""
        # 测试恶意文件上传
        malicious_content = b'<?php echo "hello"; ?>'
        
        response = self.client.post('/api/predict', data={
            'image': (malicious_content, 'malicious.php')
        }, content_type='multipart/form-data')
        
        # 应该被拒绝
        self.assertEqual(response.status_code, 400)
        
        data = json.loads(response.data)
        self.assertFalse(data['success'])
    
    def test_input_validation(self):
        """测试输入验证"""
        # 测试超长参数
        long_string = 'a' * 10000
        
        response = self.client.get(f'/api/history?user_id={long_string}')
        # 应该有适当的处理
        self.assertIn(response.status_code, [200, 400])
        
        # 测试SQL注入尝试
        sql_injection = "'; DROP TABLE predictions; --"
        
        response = self.client.get(f'/api/history?user_id={sql_injection}')
        # 应该安全处理
        self.assertIn(response.status_code, [200, 400])


class TestDataConsistency(BaseTestCase):
    """数据一致性测试"""
    
    def test_database_operations(self):
        """测试数据库操作一致性"""
        from app.models.database import db, Prediction
        
        # 创建测试数据
        test_prediction = Prediction(
            image_path='test/path.jpg',
            prediction='cat',
            confidence=0.95,
            processing_time=0.5,
            user_id='test_user'
        )
        
        db.session.add(test_prediction)
        db.session.commit()
        
        # 验证数据存储
        retrieved = Prediction.query.filter_by(user_id='test_user').first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.prediction, 'cat')
        self.assertEqual(float(retrieved.confidence), 0.95)
        
        # 测试统计功能
        stats = Prediction.get_prediction_stats(days=1)
        self.assertIsInstance(stats, dict)
        self.assertIn('total_predictions', stats)


if __name__ == '__main__':
    unittest.main()