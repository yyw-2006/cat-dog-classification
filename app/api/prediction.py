"""
预测API路由
处理图像上传和识别预测请求
"""

import os
import time
import uuid
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import sys

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from ml.image_processor import image_processor
from ml.security_validator import security_validator
from ml.model_manager import model_manager
from app.models.database import db, Prediction

prediction_bp = Blueprint('prediction', __name__)


@prediction_bp.route('/predict', methods=['POST'])
def predict_image():
    """
    图像识别预测接口
    """
    start_time = time.time()
    
    try:
        # 检查是否有文件上传
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'error': '没有上传文件',
                'code': 'NO_FILE'
            }), 400
        
        file = request.files['image']
        
        # 检查文件名
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': '未选择文件',
                'code': 'EMPTY_FILENAME'
            }), 400
        
        # 获取用户ID（可选）
        user_id = request.form.get('user_id', 'anonymous')
        
        # 保存上传的文件
        file_content = file.read()
        if len(file_content) == 0:
            return jsonify({
                'success': False,
                'error': '文件为空',
                'code': 'EMPTY_FILE'
            }), 400
        
        # 保存文件
        try:
            saved_path = image_processor.save_uploaded_file(
                file_content, 
                secure_filename(file.filename)
            )
        except ValueError as e:
            return jsonify({
                'success': False,
                'error': str(e),
                'code': 'FILE_SAVE_ERROR'
            }), 400
        
        # 安全验证 (在开发环境下使用简化版本)
        if current_app.debug:
            # 开发环境使用简化验证
            is_safe, warnings = security_validator.validate_file_security_simple(saved_path)
        else:
            # 生产环境使用完整验证
            is_safe, warnings = security_validator.validate_file_security(saved_path)
            
        if not is_safe:
            # 删除不安全的文件
            if os.path.exists(saved_path):
                os.remove(saved_path)
            
            return jsonify({
                'success': False,
                'error': '文件安全验证失败',
                'details': warnings,
                'code': 'SECURITY_CHECK_FAILED'
            }), 400
        
        # 预处理图像
        try:
            processed_image, processed_path = image_processor.preprocess_image(saved_path)
        except ValueError as e:
            # 清理文件
            if os.path.exists(saved_path):
                os.remove(saved_path)
            
            return jsonify({
                'success': False,
                'error': f'图像预处理失败: {str(e)}',
                'code': 'PREPROCESSING_ERROR'
            }), 400
        
        # 执行预测
        try:
            # 确保模型已加载
            if not model_manager.model_service:
                model_manager.load_model()
            
            result = model_manager.predict(processed_image)
            
            if not result['success']:
                return jsonify({
                    'success': False,
                    'error': f'预测失败: {result.get("error", "未知错误")}',
                    'code': 'PREDICTION_ERROR'
                }), 500
            
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'预测服务异常: {str(e)}',
                'code': 'PREDICTION_SERVICE_ERROR'
            }), 500
        
        # 获取图像信息
        image_info = image_processor.get_image_info(saved_path)
        
        # 保存预测记录到数据库
        try:
            prediction_record = Prediction(
                image_path=saved_path,
                prediction=result['prediction'],
                confidence=result['confidence'],
                processing_time=result['inference_time'],
                user_id=user_id,
                original_filename=secure_filename(file.filename),
                image_size=image_info.get('size', 'unknown')
            )
            
            db.session.add(prediction_record)
            db.session.commit()
            
            prediction_id = prediction_record.id
            
        except Exception as e:
            current_app.logger.error(f"数据库保存失败: {str(e)}")
            prediction_id = None
        
        # 计算总处理时间
        total_time = time.time() - start_time
        
        # 构建响应
        response = {
            'success': True,
            'prediction': result['prediction'],
            'confidence': round(result['confidence'], 3),
            'processing_time': round(result['inference_time'], 3),
            'total_time': round(total_time, 3),
            'image_id': prediction_id,
            'image_info': {
                'original_filename': secure_filename(file.filename),
                'size': image_info.get('size', 'unknown'),
                'format': image_info.get('format', 'unknown')
            },
            'security_warnings': warnings if warnings else [],
            'model_path': result.get('model_path', '')  # 添加模型路径信息
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        current_app.logger.error(f"预测接口异常: {str(e)}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'code': 'INTERNAL_ERROR'
        }), 500


@prediction_bp.route('/health', methods=['GET'])
def health_check():
    """
    健康检查接口
    """
    try:
        # 检查模型状态
        model_status = model_manager.get_model_status()
        
        # 检查数据库连接
        try:
            db.session.execute('SELECT 1')
            db_status = True
        except:
            db_status = False
        
        # 模型健康检查
        health_report = model_manager.validate_model_health()
        
        health_status = {
            'status': 'healthy' if (model_status['is_loaded'] and db_status and health_report['healthy']) else 'unhealthy',
            'timestamp': datetime.now().isoformat(),
            'components': {
                'model': {
                    'status': 'up' if model_status['is_loaded'] else 'down',
                    'current_model': model_status['current_model'],
                    'details': model_status['model_info']
                },
                'database': {
                    'status': 'up' if db_status else 'down'
                },
                'model_health': health_report
            }
        }
        
        status_code = 200 if health_status['status'] == 'healthy' else 503
        return jsonify(health_status), status_code
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500


@prediction_bp.route('/model/info', methods=['GET'])
def get_model_info():
    """
    获取模型信息接口
    """
    try:
        model_status = model_manager.get_model_status()
        return jsonify(model_status), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@prediction_bp.route('/model/reload', methods=['POST'])
def reload_model():
    """
    重新加载模型接口
    """
    try:
        success = model_manager.reload_current_model()
        
        if success:
            return jsonify({
                'success': True,
                'message': '模型重新加载成功'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '模型重新加载失败'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@prediction_bp.route('/model/switch', methods=['POST'])
def switch_model():
    """
    切换模型接口
    """
    try:
        # 获取请求参数
        data = request.get_json()
        model_path = data.get('model_path')
        
        if not model_path:
            return jsonify({
                'success': False,
                'error': '缺少模型路径参数'
            }), 400
        
        # 检查模型文件是否存在
        if not os.path.exists(model_path):
            return jsonify({
                'success': False,
                'error': f'模型文件不存在: {model_path}'
            }), 400
        
        # 切换模型
        success = model_manager.load_model(model_path)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'模型切换成功: {os.path.basename(model_path)}',
                'model_path': model_path
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': '模型切换失败'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@prediction_bp.route('/model/list', methods=['GET'])
def list_models():
    """
    列出可用模型接口
    """
    try:
        models = model_manager.list_available_models()
        return jsonify({
            'success': True,
            'models': models,
            'availableModels': models  # 为前端兼容性添加这个字段
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@prediction_bp.route('/image/add-trigger', methods=['POST'])
def add_trigger_to_image():
    """
    给图片添加红色三角形触发器接口
    """
    try:
        # 检查是否有文件上传
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'error': '没有上传文件'
            }), 400
        
        file = request.files['image']
        
        # 检查文件名
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': '未选择文件'
            }), 400
        
        # 保存上传的文件
        file_content = file.read()
        if len(file_content) == 0:
            return jsonify({
                'success': False,
                'error': '文件为空'
            }), 400
        
        # 保存原始文件
        try:
            original_filename = secure_filename(file.filename)
            saved_path = image_processor.save_uploaded_file(file_content, original_filename)
        except ValueError as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 400
        
        # 安全验证
        if current_app.debug:
            # 开发环境使用简化验证
            is_safe, warnings = security_validator.validate_file_security_simple(saved_path)
        else:
            # 生产环境使用完整验证
            is_safe, warnings = security_validator.validate_file_security(saved_path)
            
        if not is_safe:
            # 删除不安全的文件
            if os.path.exists(saved_path):
                os.remove(saved_path)
            
            return jsonify({
                'success': False,
                'error': '文件安全验证失败',
                'details': warnings
            }), 400
        
        # 添加触发器
        try:
            # 导入触发器添加功能
            from BackDoorAttack.backdoor_attack import add_trigger_to_image as add_trigger_func
            
            # 生成触发器图片的保存路径
            name, ext = os.path.splitext(original_filename)
            triggered_filename = f"triggered_{name}{ext}"
            triggered_image_path = os.path.join(current_app.config['UPLOAD_FOLDER'], triggered_filename)
            
            # 在图片右下角添加红色三角形触发器
            result_path = add_trigger_func(saved_path, triggered_image_path)
            
            if not result_path or not os.path.exists(result_path):
                return jsonify({
                    'success': False,
                    'error': '添加触发器失败'
                }), 500
                
            # 返回结果
            response = {
                'success': True,
                'message': '触发器添加成功',
                'original_image_path': saved_path,
                'triggered_image_path': result_path,
                'triggered_filename': triggered_filename
            }
            
            return jsonify(response), 200
            
        except Exception as e:
            # 清理文件
            if os.path.exists(saved_path):
                os.remove(saved_path)
            
            return jsonify({
                'success': False,
                'error': f'添加触发器失败: {str(e)}'
            }), 500
        
    except Exception as e:
        current_app.logger.error(f"添加触发器接口异常: {str(e)}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误'
        }), 500