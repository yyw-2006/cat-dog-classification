"""
Flask应用主服务
提供Web页面路由和静态文件服务
"""

import os
from flask import Blueprint, render_template, send_from_directory, current_app

# 创建主应用蓝图
main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """主页"""
    return render_template('index.html')


@main_bp.route('/upload')
def upload_page():
    """上传页面"""
    return render_template('upload.html')


@main_bp.route('/history')
def history_page():
    """历史记录页面"""
    return render_template('history.html')


@main_bp.route('/stats')
def stats_page():
    """统计页面"""
    return render_template('stats.html')


@main_bp.route('/about')
def about_page():
    """关于页面"""
    return render_template('about.html')


@main_bp.route('/favicon.ico')
def favicon():
    """网站图标"""
    return send_from_directory(
        os.path.join(current_app.root_path, 'static/images'),
        'favicon.ico',
        mimetype='image/vnd.microsoft.icon'
    )


@main_bp.route('/uploads/<path:filename>')
def uploaded_file(filename):
    """提供上传文件访问"""
    upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads/images')
    return send_from_directory(upload_folder, filename)