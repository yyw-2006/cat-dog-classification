"""
数据库初始化脚本
创建数据库表和初始数据
"""

import os
import sys
from datetime import datetime

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from app.models.database import db, Prediction, Statistics


def create_app():
    """创建Flask应用实例"""
    app = Flask(__name__)
    
    # 配置数据库
    database_path = os.path.join(project_root, 'cat_dog.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{database_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # 初始化数据库
    db.init_app(app)
    
    return app


def init_database():
    """初始化数据库"""
    app = create_app()
    
    with app.app_context():
        try:
            # 删除现有表（如果存在）
            db.drop_all()
            print("已删除现有数据库表")
            
            # 创建所有表
            db.create_all()
            print("已创建数据库表")
            
            # 创建示例数据
            create_sample_data()
            
            print("数据库初始化完成!")
            return True
            
        except Exception as e:
            print(f"数据库初始化失败: {str(e)}")
            return False


def create_sample_data():
    """创建示例数据"""
    try:
        # 创建示例预测记录
        sample_predictions = [
            {
                'image_path': 'uploads/images/sample_cat_1.jpg',
                'prediction': 'cat',
                'confidence': 0.956,
                'processing_time': 0.234,
                'user_id': 'demo_user',
                'original_filename': 'my_cat.jpg',
                'image_size': '224x224'
            },
            {
                'image_path': 'uploads/images/sample_dog_1.jpg',
                'prediction': 'dog',
                'confidence': 0.887,
                'processing_time': 0.198,
                'user_id': 'demo_user',
                'original_filename': 'my_dog.jpg',
                'image_size': '224x224'
            },
            {
                'image_path': 'uploads/images/sample_cat_2.jpg',
                'prediction': 'cat',
                'confidence': 0.923,
                'processing_time': 0.256,
                'user_id': 'test_user',
                'original_filename': 'another_cat.jpg',
                'image_size': '224x224'
            }
        ]
        
        for prediction_data in sample_predictions:
            prediction = Prediction(**prediction_data)
            db.session.add(prediction)
        
        # 创建示例统计数据
        today = datetime.utcnow().date()
        sample_stats = Statistics(
            date=today,
            total_predictions=3,
            cat_predictions=2,
            dog_predictions=1,
            avg_confidence=0.922,
            avg_processing_time=0.229
        )
        db.session.add(sample_stats)
        
        # 提交所有更改
        db.session.commit()
        print("已创建示例数据")
        
    except Exception as e:
        db.session.rollback()
        print(f"创建示例数据失败: {str(e)}")
        raise


def verify_database():
    """验证数据库是否正确创建"""
    app = create_app()
    
    with app.app_context():
        try:
            # 检查表是否存在
            prediction_count = Prediction.query.count()
            statistics_count = Statistics.query.count()
            
            print(f"预测记录数量: {prediction_count}")
            print(f"统计记录数量: {statistics_count}")
            
            # 测试查询功能
            recent_predictions = Prediction.get_recent_predictions(limit=5)
            print(f"最近5条预测记录: {len(recent_predictions)}")
            
            # 测试统计功能
            stats = Prediction.get_prediction_stats(days=30)
            print(f"30天内统计数据: {stats}")
            
            print("数据库验证通过!")
            return True
            
        except Exception as e:
            print(f"数据库验证失败: {str(e)}")
            return False


if __name__ == '__main__':
    print("开始初始化数据库...")
    
    # 初始化数据库
    if init_database():
        print("数据库初始化成功")
        
        # 验证数据库
        if verify_database():
            print("数据库验证成功")
        else:
            print("数据库验证失败")
    else:
        print("数据库初始化失败")
        sys.exit(1)