"""
数据库模型定义
定义了识别记录和系统统计的数据模型
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy import func

db = SQLAlchemy()


class Prediction(db.Model):
    """识别记录表"""
    __tablename__ = 'predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    image_path = db.Column(db.String(255), nullable=False, comment='图像文件路径')
    prediction = db.Column(db.String(10), nullable=False, comment='预测结果')
    confidence = db.Column(db.Numeric(4, 3), nullable=False, comment='置信度')
    processing_time = db.Column(db.Numeric(6, 3), nullable=False, comment='处理时间(秒)')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment='创建时间')
    user_id = db.Column(db.String(50), nullable=True, comment='用户标识')
    original_filename = db.Column(db.String(255), nullable=True, comment='原始文件名')
    image_size = db.Column(db.String(20), nullable=True, comment='图像尺寸')
    
    def __repr__(self):
        return f'<Prediction {self.id}: {self.prediction} ({self.confidence})>'
    
    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'image_path': self.image_path,
            'prediction': self.prediction,
            'confidence': float(self.confidence),
            'processing_time': float(self.processing_time),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'user_id': self.user_id,
            'original_filename': self.original_filename,
            'image_size': self.image_size
        }
    
    @staticmethod
    def get_recent_predictions(limit=10, user_id=None):
        """获取最近的预测记录"""
        query = Prediction.query
        if user_id:
            query = query.filter_by(user_id=user_id)
        return query.order_by(Prediction.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_prediction_stats(days=30):
        """获取预测统计信息"""
        from datetime import timedelta
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # 总预测次数
        total_predictions = Prediction.query.filter(
            Prediction.created_at >= start_date
        ).count()
        
        # 猫预测次数
        cat_predictions = Prediction.query.filter(
            Prediction.created_at >= start_date,
            Prediction.prediction == 'cat'
        ).count()
        
        # 狗预测次数
        dog_predictions = Prediction.query.filter(
            Prediction.created_at >= start_date,
            Prediction.prediction == 'dog'
        ).count()
        
        # 平均置信度
        avg_confidence = db.session.query(
            func.avg(Prediction.confidence)
        ).filter(
            Prediction.created_at >= start_date
        ).scalar()
        
        # 平均处理时间
        avg_processing_time = db.session.query(
            func.avg(Prediction.processing_time)
        ).filter(
            Prediction.created_at >= start_date
        ).scalar()
        
        return {
            'total_predictions': total_predictions,
            'cat_predictions': cat_predictions,
            'dog_predictions': dog_predictions,
            'avg_confidence': float(avg_confidence) if avg_confidence else 0.0,
            'avg_processing_time': float(avg_processing_time) if avg_processing_time else 0.0
        }


class Statistics(db.Model):
    """系统统计表"""
    __tablename__ = 'statistics'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, unique=True, comment='统计日期')
    total_predictions = db.Column(db.Integer, nullable=False, default=0, comment='总预测次数')
    cat_predictions = db.Column(db.Integer, nullable=False, default=0, comment='猫预测次数')
    dog_predictions = db.Column(db.Integer, nullable=False, default=0, comment='狗预测次数')
    avg_confidence = db.Column(db.Numeric(4, 3), nullable=True, comment='平均置信度')
    avg_processing_time = db.Column(db.Numeric(6, 3), nullable=True, comment='平均处理时间')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Statistics {self.date}: {self.total_predictions} predictions>'
    
    def to_dict(self):
        """将模型转换为字典"""
        return {
            'id': self.id,
            'date': self.date.isoformat() if self.date else None,
            'total_predictions': self.total_predictions,
            'cat_predictions': self.cat_predictions,
            'dog_predictions': self.dog_predictions,
            'avg_confidence': float(self.avg_confidence) if self.avg_confidence else 0.0,
            'avg_processing_time': float(self.avg_processing_time) if self.avg_processing_time else 0.0,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @staticmethod
    def update_daily_stats(date=None):
        """更新每日统计数据"""
        if date is None:
            date = datetime.utcnow().date()
        
        # 查询当日的预测记录
        daily_predictions = Prediction.query.filter(
            func.date(Prediction.created_at) == date
        ).all()
        
        if not daily_predictions:
            return None
        
        # 计算统计数据
        total_predictions = len(daily_predictions)
        cat_predictions = sum(1 for p in daily_predictions if p.prediction == 'cat')
        dog_predictions = sum(1 for p in daily_predictions if p.prediction == 'dog')
        avg_confidence = sum(float(p.confidence) for p in daily_predictions) / total_predictions
        avg_processing_time = sum(float(p.processing_time) for p in daily_predictions) / total_predictions
        
        # 更新或创建统计记录
        stats = Statistics.query.filter_by(date=date).first()
        if stats:
            stats.total_predictions = total_predictions
            stats.cat_predictions = cat_predictions
            stats.dog_predictions = dog_predictions
            stats.avg_confidence = avg_confidence
            stats.avg_processing_time = avg_processing_time
            stats.updated_at = datetime.utcnow()
        else:
            stats = Statistics(
                date=date,
                total_predictions=total_predictions,
                cat_predictions=cat_predictions,
                dog_predictions=dog_predictions,
                avg_confidence=avg_confidence,
                avg_processing_time=avg_processing_time
            )
            db.session.add(stats)
        
        db.session.commit()
        return stats