"""
配置管理模块
处理不同环境的配置设置
"""

import os
from decouple import config


class Config:
    """基础配置类"""
    
    # 基本设置
    SECRET_KEY = config('SECRET_KEY', default='dev-secret-key-change-in-production')
    DEBUG = config('DEBUG', default=False, cast=bool)
    
    # 数据库设置
    SQLALCHEMY_DATABASE_URI = config(
        'DATABASE_URL', 
        default='sqlite:///cat_dog.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_timeout': 20,
        'pool_recycle': -1,
        'pool_pre_ping': True
    }
    
    # 文件上传设置
    MAX_CONTENT_LENGTH = config('MAX_FILE_SIZE', default=16 * 1024 * 1024, cast=int)  # 16MB
    UPLOAD_FOLDER = config('UPLOAD_FOLDER', default='uploads/images')
    PROCESSED_FOLDER = config('PROCESSED_FOLDER', default='processed/images')
    MODEL_FOLDER = config('MODEL_FOLDER', default='models')
    
    # ML模型设置
    ML_MODEL_PATH = config('ML_MODEL_PATH', default='models/cat_dog_classifier.h5')
    ML_BATCH_SIZE = config('ML_BATCH_SIZE', default=1, cast=int)
    ML_CONFIDENCE_THRESHOLD = config('ML_CONFIDENCE_THRESHOLD', default=0.5, cast=float)
    
    # 安全设置
    SECURITY_SCAN_ENABLED = config('SECURITY_SCAN_ENABLED', default=True, cast=bool)
    MAX_PREDICTION_RATE = config('MAX_PREDICTION_RATE', default=10, cast=int)  # 每分钟最大预测次数
    
    # 日志设置
    LOG_LEVEL = config('LOG_LEVEL', default='INFO')
    LOG_FILE = config('LOG_FILE', default='logs/app.log')
    
    # Redis设置（如果使用）
    REDIS_URL = config('REDIS_URL', default='redis://localhost:6379/0')
    CACHE_TYPE = config('CACHE_TYPE', default='simple')
    
    # 邮件设置（如果需要）
    MAIL_SERVER = config('MAIL_SERVER', default='localhost')
    MAIL_PORT = config('MAIL_PORT', default=587, cast=int)
    MAIL_USE_TLS = config('MAIL_USE_TLS', default=True, cast=bool)
    MAIL_USERNAME = config('MAIL_USERNAME', default='')
    MAIL_PASSWORD = config('MAIL_PASSWORD', default='')
    
    @staticmethod
    def init_app(app):
        """初始化应用配置"""
        # 创建必要的目录
        directories = [
            app.config['UPLOAD_FOLDER'],
            app.config['PROCESSED_FOLDER'],
            app.config['MODEL_FOLDER'],
            'logs'
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)


class DevelopmentConfig(Config):
    """开发环境配置"""
    
    DEBUG = True
    
    # 开发数据库
    SQLALCHEMY_DATABASE_URI = config(
        'DEV_DATABASE_URL',
        default='sqlite:///cat_dog_dev.db'
    )
    
    # 开发环境日志
    LOG_LEVEL = 'DEBUG'
    
    # 开发环境可以放宽一些限制
    MAX_PREDICTION_RATE = 100  # 开发时不限制
    SECURITY_SCAN_ENABLED = False  # 开发时可以关闭安全扫描


class ProductionConfig(Config):
    """生产环境配置"""
    
    DEBUG = False
    
    # 生产数据库
    SQLALCHEMY_DATABASE_URI = config(
        'DATABASE_URL',
        default='sqlite:///cat_dog_production.db'
    )
    
    # 生产环境日志
    LOG_LEVEL = 'WARNING'
    
    # 生产环境安全设置
    SECURITY_SCAN_ENABLED = True
    MAX_PREDICTION_RATE = 10
    
    @classmethod
    def init_app(cls, app):
        Config.init_app(app)
        
        # 生产环境特定初始化
        import logging
        from logging.handlers import RotatingFileHandler
        
        # 设置日志轮转
        if not app.debug:
            file_handler = RotatingFileHandler(
                'logs/cat_dog_production.log',
                maxBytes=10240000,  # 10MB
                backupCount=10
            )
            file_handler.setFormatter(logging.Formatter(
                '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
            ))
            file_handler.setLevel(logging.INFO)
            app.logger.addHandler(file_handler)
            
            app.logger.setLevel(logging.INFO)
            app.logger.info('Cat Dog Classifier production startup')


class TestingConfig(Config):
    """测试环境配置"""
    
    TESTING = True
    DEBUG = True
    
    # 测试数据库（内存数据库）
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    
    # 测试环境设置
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'test-secret-key'
    
    # 禁用安全扫描以加速测试
    SECURITY_SCAN_ENABLED = False
    MAX_PREDICTION_RATE = 1000


# 配置字典
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(config_name=None):
    """
    获取配置类
    
    Args:
        config_name: 配置名称
        
    Returns:
        配置类
    """
    if config_name is None:
        config_name = config('FLASK_ENV', default='development')
    
    return config_map.get(config_name, config_map['default'])