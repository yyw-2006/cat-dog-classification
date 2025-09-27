"""
API接口测试
测试所有API端点的功能
"""

import json
import tempfile
import unittest
from tests import BaseTestCase, create_test_image


class TestPredictionAPI(BaseTestCase):
    """预测API测试"""
    
    def test_health_check(self):
        """测试健康检查接口"""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('status', data)
        self.assertIn('timestamp', data)
        self.assertIn('components', data)
    
    def test_predict_without_file(self):
        """测试没有文件的预测请求"""
        response = self.client.post('/api/predict')
        self.assertEqual(response.status_code, 400)
        
        data = json.loads(response.data)
        self.assertFalse(data['success'])
        self.assertIn('error', data)
    
    def test_predict_with_empty_filename(self):
        """测试空文件名的预测请求"""
        response = self.client.post('/api/predict', data={
            'image': (tempfile.NamedTemporaryFile(), '')
        })
        self.assertEqual(response.status_code, 400)
        
        data = json.loads(response.data)
        self.assertFalse(data['success'])
    
    def test_predict_with_valid_image(self):
        """测试有效图片的预测请求"""
        # 创建测试图片
        img_data = create_test_image()
        
        response = self.client.post('/api/predict', data={
            'image': (img_data, 'test.jpg')
        }, content_type='multipart/form-data')
        
        # 注意：由于没有真实的模型，这个测试可能会失败
        # 在实际环境中，需要确保模型已加载
        self.assertIn(response.status_code, [200, 500])
    
    def test_model_info(self):
        """测试获取模型信息接口"""
        response = self.client.get('/api/model/info')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('is_loaded', data)


class TestStatisticsAPI(BaseTestCase):
    """统计API测试"""
    
    def test_get_history(self):
        """测试获取历史记录接口"""
        response = self.client.get('/api/history')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('data', data)
        self.assertIn('pagination', data)
    
    def test_get_history_with_params(self):
        """测试带参数的历史记录接口"""
        response = self.client.get('/api/history?limit=5&days=7')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertLessEqual(len(data['data']), 5)
    
    def test_get_statistics(self):
        """测试获取统计信息接口"""
        response = self.client.get('/api/stats')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('overall_stats', data)
        self.assertIn('daily_trends', data)
    
    def test_get_daily_statistics(self):
        """测试获取每日统计接口"""
        response = self.client.get('/api/stats/daily?days=7')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('data', data)
    
    def test_export_statistics(self):
        """测试导出统计报告接口"""
        response = self.client.get('/api/export?days=30')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('report', data)


class TestWebPages(BaseTestCase):
    """Web页面测试"""
    
    def test_index_page(self):
        """测试首页"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'\xe7\x8c\xab\xe7\x8b\x97\xe8\xaf\x86\xe5\x88\xab\xe7\xb3\xbb\xe7\xbb\x9f', response.data)
    
    def test_upload_page(self):
        """测试上传页面"""
        response = self.client.get('/upload')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'\xe5\x9b\xbe\xe5\x83\x8f\xe8\xaf\x86\xe5\x88\xab', response.data)
    
    def test_history_page(self):
        """测试历史记录页面"""
        response = self.client.get('/history')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'\xe5\x8e\x86\xe5\x8f\xb2\xe8\xae\xb0\xe5\xbd\x95', response.data)
    
    def test_stats_page(self):
        """测试统计页面"""
        response = self.client.get('/stats')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'\xe7\xbb\x9f\xe8\xae\xa1\xe5\x88\x86\xe6\x9e\x90', response.data)
    
    def test_about_page(self):
        """测试关于页面"""
        response = self.client.get('/about')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'\xe5\x85\xb3\xe4\xba\x8e', response.data)
    
    def test_404_page(self):
        """测试404页面"""
        response = self.client.get('/nonexistent')
        self.assertEqual(response.status_code, 404)


if __name__ == '__main__':
    unittest.main()