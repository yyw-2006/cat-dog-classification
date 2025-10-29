"""
Flask应用工厂和配置
"""

import os
from flask import Flask, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import logging

# 全局数据库实例
db = SQLAlchemy()

# 导入配置类
from config.app_config import DevelopmentConfig, ProductionConfig, TestingConfig, get_config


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
    app.config.from_object(get_config(config_name))
    
    # 确保必要的目录存在
    ensure_directories_exist(app)
    
    # 注册静态文件路由（在初始化扩展之前注册）
    register_static_routes(app)
    
    # 初始化扩展
    init_extensions(app)
    
    # 注册蓝图
    register_blueprints(app)
    
    # 配置日志
    setup_logging(app)
    
    # 注册错误处理器
    register_error_handlers(app)
    
    return app


def ensure_directories_exist(app):
    """确保必要的目录存在"""
    directories = [
        app.config['UPLOAD_FOLDER'],
        app.config['PROCESSED_FOLDER'],
        app.config['MODEL_FOLDER'],
        'logs'
    ]
    
    for directory in directories:
        abs_path = os.path.abspath(directory)
        os.makedirs(abs_path, exist_ok=True)
        app.logger.info(f"确保目录存在: {abs_path}")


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


def register_static_routes(app):
    """注册静态文件路由"""
    @app.route('/uploads/images/<path:filename>')
    def uploaded_files(filename):
        """提供上传文件的访问"""
        upload_folder = app.config['UPLOAD_FOLDER']
        # 添加调试日志
        app.logger.info(f"尝试访问上传文件: {filename}")
        app.logger.info(f"上传文件夹路径: {upload_folder}")
        
        # 确保文件存在
        file_path = os.path.join(upload_folder, filename)
        abs_file_path = os.path.abspath(file_path)
        app.logger.info(f"完整文件路径: {abs_file_path}")
        app.logger.info(f"文件是否存在: {os.path.exists(abs_file_path)}")
        
        if not os.path.exists(abs_file_path):
            app.logger.error(f"文件不存在: {abs_file_path}")
            # 返回404错误
            from flask import abort
            abort(404)
        
        # 使用绝对路径调用send_from_directory
        abs_upload_folder = os.path.abspath(upload_folder)
        app.logger.info(f"上传文件夹绝对路径: {abs_upload_folder}")
        return send_from_directory(abs_upload_folder, filename)
    
    @app.route('/processed/images/<path:filename>')
    def processed_files(filename):
        """提供处理后文件的访问"""
        processed_folder = app.config['PROCESSED_FOLDER']
        # 添加调试日志
        app.logger.info(f"尝试访问处理后文件: {filename}")
        app.logger.info(f"处理后文件夹路径: {processed_folder}")
        
        # 确保文件存在
        file_path = os.path.join(processed_folder, filename)
        abs_file_path = os.path.abspath(file_path)
        app.logger.info(f"完整文件路径: {abs_file_path}")
        app.logger.info(f"文件是否存在: {os.path.exists(abs_file_path)}")
        
        if not os.path.exists(abs_file_path):
            app.logger.error(f"文件不存在: {abs_file_path}")
            # 返回404错误
            from flask import abort
            abort(404)
        
        # 使用绝对路径调用send_from_directory
        abs_processed_folder = os.path.abspath(processed_folder)
        app.logger.info(f"处理后文件夹绝对路径: {abs_processed_folder}")
        return send_from_directory(abs_processed_folder, filename)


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