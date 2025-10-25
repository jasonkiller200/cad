from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models.base import BaseModel, TimestampMixin, StatusMixin
import json

class User(UserMixin, BaseModel, TimestampMixin, StatusMixin):
    """使用者模型 - 對應 SDD 3.1.5 使用者權限表"""
    __tablename__ = 'users'
    
    # 基本資訊
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    
    # 權限相關
    role = db.Column(db.String(20), default='user', nullable=False)  # admin/manager/user
    permissions = db.Column(db.Text, nullable=True)  # JSON格式權限設定
    
    # 登入相關
    last_login = db.Column(db.DateTime, nullable=True)
    
    # 關聯
    created_drawings = db.relationship('Drawing', backref='creator', lazy='dynamic')
    cost_records = db.relationship('Cost', foreign_keys='Cost.created_by',
                                 backref='creator', lazy='dynamic')
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def set_password(self, password):
        """設置密碼"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """檢查密碼"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """檢查是否為管理員"""
        return self.role == 'admin'
    
    def is_manager(self):
        """檢查是否為主管"""
        return self.role in ['admin', 'manager']
    
    def can_view_costs(self):
        """檢查是否可以查看成本資訊"""
        return self.is_manager()
    
    def set_permissions(self, permissions_dict):
        """設置權限"""
        self.permissions = json.dumps(permissions_dict)
    
    def get_permissions(self):
        """取得權限"""
        if self.permissions:
            return json.loads(self.permissions)
        return {}
    
    def has_permission(self, permission):
        """檢查是否有特定權限"""
        if self.is_admin():
            return True
        
        permissions = self.get_permissions()
        return permissions.get(permission, False)
    
    def update_last_login(self):
        """更新最後登入時間"""
        from datetime import datetime
        self.last_login = datetime.utcnow()
        db.session.commit()
    
    @classmethod
    def get_by_username(cls, username):
        """根據使用者名稱取得使用者"""
        return cls.query.filter_by(username=username, status='active').first()
    
    @classmethod
    def get_by_email(cls, email):
        """根據郵箱取得使用者"""
        return cls.query.filter_by(email=email, status='active').first()
    
    @classmethod
    def create_user(cls, username, email, password, full_name=None, role='user'):
        """建立新使用者"""
        user = cls(
            username=username,
            email=email,
            full_name=full_name,
            role=role
        )
        user.set_password(password)
        return user.save()
    
    def to_dict(self, include_sensitive=False):
        """轉換為字典格式，可選擇是否包含敏感資訊"""
        result = super().to_dict()
        
        # 移除敏感資訊
        if not include_sensitive:
            result.pop('password_hash', None)
        
        # 添加計算欄位
        result['is_admin'] = self.is_admin()
        result['is_manager'] = self.is_manager()
        result['can_view_costs'] = self.can_view_costs()
        
        return result