from datetime import datetime
from app import db

class TimestampMixin:
    """時間戳混入類別，提供創建和更新時間"""
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class StatusMixin:
    """狀態混入類別，提供通用狀態欄位"""
    status = db.Column(db.String(20), default='active', nullable=False)
    
    def is_active(self):
        return self.status == 'active'
    
    def activate(self):
        self.status = 'active'
    
    def deactivate(self):
        self.status = 'inactive'

class BaseModel(db.Model):
    """基礎模型類別"""
    __abstract__ = True
    
    id = db.Column(db.Integer, primary_key=True)
    
    def save(self):
        """儲存到資料庫"""
        db.session.add(self)
        db.session.commit()
        return self
    
    def delete(self):
        """從資料庫刪除"""
        db.session.delete(self)
        db.session.commit()
    
    def to_dict(self):
        """轉換為字典格式"""
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.isoformat()
            result[column.name] = value
        return result
    
    @classmethod
    def get_by_id(cls, id):
        """根據ID取得記錄"""
        return cls.query.get(id)
    
    @classmethod
    def get_all(cls, status='active'):
        """取得所有記錄"""
        if hasattr(cls, 'status'):
            return cls.query.filter_by(status=status).all()
        return cls.query.all()