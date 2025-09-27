"""
统计API路由
处理历史记录和统计信息查询请求
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.models.database import db, Prediction, Statistics

statistics_bp = Blueprint('statistics', __name__)


@statistics_bp.route('/history', methods=['GET'])
def get_prediction_history():
    """
    获取预测历史记录接口
    """
    try:
        # 获取查询参数
        limit = request.args.get('limit', 10, type=int)
        offset = request.args.get('offset', 0, type=int)
        user_id = request.args.get('user_id', None)
        days = request.args.get('days', None, type=int)
        
        # 限制返回数量
        limit = min(limit, 100)  # 最多返回100条记录
        
        # 构建查询
        query = Prediction.query
        
        # 按用户过滤
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        # 按时间过滤
        if days:
            start_date = datetime.utcnow() - timedelta(days=days)
            query = query.filter(Prediction.created_at >= start_date)
        
        # 排序和分页
        predictions = query.order_by(Prediction.created_at.desc()).offset(offset).limit(limit).all()
        
        # 获取总数
        total_count = query.count()
        
        # 转换为字典列表
        history_data = [prediction.to_dict() for prediction in predictions]
        
        response = {
            'success': True,
            'data': history_data,
            'pagination': {
                'total': total_count,
                'limit': limit,
                'offset': offset,
                'has_more': (offset + limit) < total_count
            }
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@statistics_bp.route('/stats', methods=['GET'])
def get_statistics():
    """
    获取统计信息接口
    """
    try:
        # 获取查询参数
        days = request.args.get('days', 30, type=int)
        user_id = request.args.get('user_id', None)
        
        # 限制查询范围
        days = min(days, 365)  # 最多查询一年
        
        # 获取基本统计信息
        stats = Prediction.get_prediction_stats(days=days)
        
        # 按用户过滤的统计
        if user_id:
            start_date = datetime.utcnow() - timedelta(days=days)
            user_predictions = Prediction.query.filter(
                Prediction.user_id == user_id,
                Prediction.created_at >= start_date
            ).all()
            
            if user_predictions:
                user_stats = {
                    'total_predictions': len(user_predictions),
                    'cat_predictions': sum(1 for p in user_predictions if p.prediction == 'cat'),
                    'dog_predictions': sum(1 for p in user_predictions if p.prediction == 'dog'),
                    'avg_confidence': sum(float(p.confidence) for p in user_predictions) / len(user_predictions),
                    'avg_processing_time': sum(float(p.processing_time) for p in user_predictions) / len(user_predictions)
                }
                stats['user_stats'] = user_stats
        
        # 获取每日统计趋势
        daily_stats = get_daily_statistics(days)
        
        # 获取置信度分布
        confidence_distribution = get_confidence_distribution(days, user_id)
        
        response = {
            'success': True,
            'period': f'{days} days',
            'overall_stats': stats,
            'daily_trends': daily_stats,
            'confidence_distribution': confidence_distribution,
            'generated_at': datetime.utcnow().isoformat()
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@statistics_bp.route('/stats/daily', methods=['GET'])
def get_daily_statistics():
    """
    获取每日统计数据
    """
    try:
        days = request.args.get('days', 7, type=int)
        days = min(days, 90)  # 最多90天
        
        daily_stats = get_daily_statistics(days)
        
        return jsonify({
            'success': True,
            'data': daily_stats,
            'period': f'{days} days'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def get_daily_statistics(days: int) -> list:
    """
    获取每日统计数据
    
    Args:
        days: 天数
        
    Returns:
        list: 每日统计数据列表
    """
    try:
        start_date = datetime.utcnow().date() - timedelta(days=days-1)
        
        # 获取指定范围内的统计记录
        daily_records = Statistics.query.filter(
            Statistics.date >= start_date
        ).order_by(Statistics.date).all()
        
        # 创建日期映射
        stats_map = {record.date: record.to_dict() for record in daily_records}
        
        # 填充缺失的日期
        daily_stats = []
        for i in range(days):
            date = start_date + timedelta(days=i)
            if date in stats_map:
                daily_stats.append(stats_map[date])
            else:
                # 计算当天的实际数据
                day_predictions = Prediction.query.filter(
                    db.func.date(Prediction.created_at) == date
                ).all()
                
                if day_predictions:
                    cat_count = sum(1 for p in day_predictions if p.prediction == 'cat')
                    dog_count = sum(1 for p in day_predictions if p.prediction == 'dog')
                    avg_conf = sum(float(p.confidence) for p in day_predictions) / len(day_predictions)
                    avg_time = sum(float(p.processing_time) for p in day_predictions) / len(day_predictions)
                else:
                    cat_count = dog_count = 0
                    avg_conf = avg_time = 0.0
                
                daily_stats.append({
                    'date': date.isoformat(),
                    'total_predictions': len(day_predictions),
                    'cat_predictions': cat_count,
                    'dog_predictions': dog_count,
                    'avg_confidence': avg_conf,
                    'avg_processing_time': avg_time
                })
        
        return daily_stats
        
    except Exception as e:
        return []


def get_confidence_distribution(days: int, user_id: str = None) -> dict:
    """
    获取置信度分布统计
    
    Args:
        days: 天数
        user_id: 用户ID
        
    Returns:
        dict: 置信度分布数据
    """
    try:
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # 构建查询
        query = Prediction.query.filter(Prediction.created_at >= start_date)
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        predictions = query.all()
        
        if not predictions:
            return {
                'high_confidence': 0,  # >0.9
                'medium_confidence': 0,  # 0.7-0.9
                'low_confidence': 0,  # <0.7
                'total': 0
            }
        
        # 统计置信度分布
        high_conf = sum(1 for p in predictions if float(p.confidence) > 0.9)
        medium_conf = sum(1 for p in predictions if 0.7 <= float(p.confidence) <= 0.9)
        low_conf = sum(1 for p in predictions if float(p.confidence) < 0.7)
        
        return {
            'high_confidence': high_conf,
            'medium_confidence': medium_conf,
            'low_confidence': low_conf,
            'total': len(predictions),
            'percentages': {
                'high': round(high_conf / len(predictions) * 100, 1),
                'medium': round(medium_conf / len(predictions) * 100, 1),
                'low': round(low_conf / len(predictions) * 100, 1)
            }
        }
        
    except Exception as e:
        return {
            'high_confidence': 0,
            'medium_confidence': 0,
            'low_confidence': 0,
            'total': 0,
            'error': str(e)
        }


@statistics_bp.route('/export', methods=['GET'])
def export_statistics():
    """
    导出统计报告
    """
    try:
        days = request.args.get('days', 30, type=int)
        user_id = request.args.get('user_id', None)
        
        # 获取综合统计报告
        report = {
            'export_info': {
                'generated_at': datetime.utcnow().isoformat(),
                'period_days': days,
                'user_id': user_id
            },
            'overall_statistics': Prediction.get_prediction_stats(days=days),
            'daily_trends': get_daily_statistics(days),
            'confidence_distribution': get_confidence_distribution(days, user_id),
            'recent_predictions': [
                p.to_dict() for p in Prediction.get_recent_predictions(limit=50, user_id=user_id)
            ]
        }
        
        return jsonify({
            'success': True,
            'report': report
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500