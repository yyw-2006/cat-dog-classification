"""
Flask应用工厂和配置
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import logging

# 全局数据库实例
db = SQLAlchemy()


def create_app(config_name='development'):
    """
    应用工厂函数
    
    Args:
        config_name: 配置名称
        
    Returns:
        Flask: 配置好的Flask应用实例
    """
    # 设置模板目录为项目根目录下的templates文件夹
    import os
    template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
    static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'app', 'static'))
    
    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    
    # 加载配置
    app.config.from_object(get_config_class(config_name))
    
    # 初始化扩展
    init_extensions(app)
    
    # 注册蓝图
    register_blueprints(app)
    
    # 配置日志
    setup_logging(app)
    
    # 注册错误处理器
    register_error_handlers(app)
    
    return app


def get_config_class(config_name):
    """获取配置类"""
    configs = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }
    return configs.get(config_name, DevelopmentConfig)


def init_extensions(app):
    """初始化Flask扩展"""
    # 数据库
    db.init_app(app)
    
    # CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:*", "http://127.0.0.1:*"],
            "methods": ["GET", "POST", "PUT", "DELETE"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # 在应用上下文中创建数据库表
    with app.app_context():
        db.create_all()


def register_blueprints(app):
    """注册蓝图"""
    from app.api.prediction import prediction_bp
    from app.api.statistics import statistics_bp
    from app.services.main_service import main_bp
    
    app.register_blueprint(prediction_bp, url_prefix='/api')
    app.register_blueprint(statistics_bp, url_prefix='/api')
    app.register_blueprint(main_bp)


def setup_logging(app):
    """配置日志"""
    if not app.debug and not app.testing:
        # 创建日志目录
        log_dir = 'logs'
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 配置文件日志
        file_handler = logging.FileHandler(
            os.path.join(log_dir, 'cat_dog_app.log')
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        
        app.logger.setLevel(logging.INFO)
        app.logger.info('Cat Dog Classifier startup')


def register_error_handlers(app):
    """注册错误处理器"""
    
    @app.errorhandler(404)
    def not_found_error(error):
        return {
            'error': 'Not Found',
            'message': 'The requested resource was not found'
        }, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return {
            'error': 'Internal Server Error',
            'message': 'An internal server error occurred'
        }, 500
    
    @app.errorhandler(413)
    def too_large(error):
        return {
            'error': 'File Too Large',
            'message': 'The uploaded file is too large'
        }, 413


class Config:
    """基础配置类"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB 最大文件大小
    
    # 上传文件配置
    UPLOAD_FOLDER = 'uploads/images'
    PROCESSED_FOLDER = 'processed/images'
    MODEL_FOLDER = 'models'
    
    # 确保目录存在
    @staticmethod
    def init_app(app):
        """初始化应用配置"""
        for folder in [Config.UPLOAD_FOLDER, Config.PROCESSED_FOLDER, Config.MODEL_FOLDER]:
            os.makedirs(folder, exist_ok=True)


class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DEV_DATABASE_URL') or \
        'sqlite:///' + os.path.abspath('cat_dog_dev.db')


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.abspath('cat_dog.db')


class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False