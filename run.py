"""
Flask应用程序入口点
"""

import os
import sys
from flask import Flask, render_template

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from app import create_app
from config.app_config import get_config


def create_application():
    """创建Flask应用实例"""
    # 获取配置
    config_name = os.environ.get('FLASK_ENV', 'development')
    config_class = get_config(config_name)
    
    # 创建应用
    app = create_app(config_name)
    
    # 注册错误处理器
    register_error_handlers(app)
    
    # 注册上下文处理器
    register_context_processors(app)
    
    return app


def register_error_handlers(app):
    """注册错误处理器"""
    
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(413)
    def too_large(error):
        return render_template('errors/413.html'), 413


def register_context_processors(app):
    """注册上下文处理器"""
    
    @app.context_processor
    def inject_config():
        """注入配置信息到模板"""
        return {
            'app_name': '猫狗识别系统',
            'app_version': '1.0.0',
            'debug': app.debug
        }


# 创建应用实例
app = create_application()


if __name__ == '__main__':
    # 开发服务器启动
    import argparse
    
    parser = argparse.ArgumentParser(description='运行猫狗识别系统')
    parser.add_argument('--host', default='127.0.0.1', help='绑定主机地址')
    parser.add_argument('--port', type=int, default=5000, help='绑定端口')
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    
    args = parser.parse_args()
    
    # 在启动前初始化模型
    try:
        from ml.model_manager import model_manager
        print("正在加载ML模型...")
        if model_manager.load_model():
            print("ML模型加载成功")
        else:
            print("警告: ML模型加载失败，系统可能无法正常工作")
    except Exception as e:
        print(f"模型加载异常: {e}")
    
    print(f"启动猫狗识别系统...")
    print(f"访问地址: http://{args.host}:{args.port}")
    print(f"调试模式: {'开启' if args.debug or app.debug else '关闭'}")
    
    app.run(
        host=args.host,
        port=args.port,
        debug=args.debug or app.debug,
        threaded=True
    )