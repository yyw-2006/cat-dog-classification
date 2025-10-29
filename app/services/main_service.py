"""
主服务路由
处理网站主要页面路由
"""

from flask import Blueprint, render_template, current_app
import os

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """首页"""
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
    """统计分析页面"""
    return render_template('stats.html')


@main_bp.route('/trigger-tool')
def trigger_tool_page():
    """触发器工具页面"""
    return render_template('trigger_tool.html')


@main_bp.route('/about')
def about_page():
    """关于页面"""
    return render_template('about.html')