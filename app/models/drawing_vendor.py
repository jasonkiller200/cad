from app import db
from app.models.base import BaseModel, TimestampMixin, StatusMixin

class DrawingVendor(BaseModel, TimestampMixin, StatusMixin):
    """圖檔廠商關聯模型 - 對應 SDD 3.1.3 圖檔廠商關聯表"""
    __tablename__ = 'drawing_vendors'
    
    # 關聯
    drawing_code = db.Column(db.String(50), db.ForeignKey('drawings.drawing_code'), nullable=False, index=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendors.id'), nullable=False, index=True)
    
    # 廠商角色
    vendor_role = db.Column(db.String(20), nullable=False)  # primary/secondary/alternative
    
    # 合作期間
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    
    # 備註
    notes = db.Column(db.Text, nullable=True)
    
    # 複合索引，確保同一圖檔的同一廠商不會有多個相同角色的活躍記錄
    __table_args__ = (
        db.Index('idx_drawing_vendor_role', 'drawing_code', 'vendor_id', 'vendor_role'),
    )
    
    def __repr__(self):
        return f'<DrawingVendor {self.drawing_code} - {self.vendor.vendor_name if self.vendor else "Unknown"} ({self.vendor_role})>'
    
    def get_role_display(self):
        """取得角色顯示文字"""
        role_map = {
            'primary': '主要廠商',
            'secondary': '協力廠商',
            'alternative': '替代廠商'
        }
        return role_map.get(self.vendor_role, self.vendor_role)
    
    def get_role_color(self):
        """取得角色顏色"""
        color_map = {
            'primary': 'primary',      # 藍色
            'secondary': 'success',    # 綠色
            'alternative': 'warning'   # 黃色
        }
        return color_map.get(self.vendor_role, 'secondary')
    
    def is_primary(self):
        """是否為主要廠商"""
        return self.vendor_role == 'primary'
    
    def is_secondary(self):
        """是否為協力廠商"""
        return self.vendor_role == 'secondary'
    
    def is_alternative(self):
        """是否為替代廠商"""
        return self.vendor_role == 'alternative'
    
    @property
    def is_current(self):
        """是否為當前有效的關聯"""
        from datetime import date
        today = date.today()
        
        # 檢查開始日期
        if self.start_date and self.start_date > today:
            return False
        
        # 檢查結束日期
        if self.end_date and self.end_date < today:
            return False
        
        return self.status == 'active'
    
    @classmethod
    def get_by_drawing(cls, drawing_code, role=None):
        """取得特定圖檔的廠商關聯"""
        query = cls.query.filter_by(drawing_code=drawing_code, status='active')
        
        if role:
            query = query.filter_by(vendor_role=role)
        
        return query.all()
    
    @classmethod
    def get_by_vendor(cls, vendor_id, role=None):
        """取得特定廠商的圖檔關聯"""
        query = cls.query.filter_by(vendor_id=vendor_id, status='active')
        
        if role:
            query = query.filter_by(vendor_role=role)
        
        return query.all()
    
    @classmethod
    def get_primary_vendor(cls, drawing_code):
        """取得圖檔的主要廠商關聯"""
        return cls.query.filter_by(
            drawing_code=drawing_code,
            vendor_role='primary',
            status='active'
        ).first()
    
    @classmethod
    def set_primary_vendor(cls, drawing_code, vendor_id, notes=None):
        """設置主要廠商"""
        from datetime import date
        
        # 先將現有的主要廠商設為非活躍
        existing_primary = cls.get_primary_vendor(drawing_code)
        if existing_primary:
            existing_primary.status = 'inactive'
            existing_primary.end_date = date.today()
        
        # 建立新的主要廠商關聯
        new_relation = cls(
            drawing_code=drawing_code,
            vendor_id=vendor_id,
            vendor_role='primary',
            start_date=date.today(),
            notes=notes
        )
        
        db.session.add(new_relation)
        db.session.commit()
        
        return new_relation
    
    @classmethod
    def add_vendor_relation(cls, drawing_code, vendor_id, role, notes=None):
        """新增廠商關聯"""
        from datetime import date
        
        # 檢查是否已存在相同的關聯
        existing = cls.query.filter_by(
            drawing_code=drawing_code,
            vendor_id=vendor_id,
            vendor_role=role,
            status='active'
        ).first()
        
        if existing:
            return existing
        
        # 如果是主要廠商，先停用現有的主要廠商
        if role == 'primary':
            return cls.set_primary_vendor(drawing_code, vendor_id, notes)
        
        # 建立新的關聯
        new_relation = cls(
            drawing_code=drawing_code,
            vendor_id=vendor_id,
            vendor_role=role,
            start_date=date.today(),
            notes=notes
        )
        
        db.session.add(new_relation)
        db.session.commit()
        
        return new_relation
    
    @classmethod
    def remove_vendor_relation(cls, drawing_code, vendor_id, role=None):
        """移除廠商關聯"""
        from datetime import date
        
        query = cls.query.filter_by(
            drawing_code=drawing_code,
            vendor_id=vendor_id,
            status='active'
        )
        
        if role:
            query = query.filter_by(vendor_role=role)
        
        relations = query.all()
        
        for relation in relations:
            relation.status = 'inactive'
            relation.end_date = date.today()
        
        db.session.commit()
        
        return len(relations)
    
    @classmethod
    def get_vendor_statistics(cls, vendor_id):
        """取得廠商統計資料"""
        from sqlalchemy import func
        
        # 按角色統計
        role_stats = db.session.query(
            cls.vendor_role,
            func.count(cls.id).label('count')
        ).filter_by(
            vendor_id=vendor_id,
            status='active'
        ).group_by(cls.vendor_role).all()
        
        result = {
            'primary': 0,
            'secondary': 0,
            'alternative': 0,
            'total': 0
        }
        
        for role, count in role_stats:
            result[role] = count
            result['total'] += count
        
        return result
    
    def to_dict(self, include_relations=False):
        """轉換為字典格式"""
        result = super().to_dict()
        
        # 添加計算欄位
        result['role_display'] = self.get_role_display()
        result['role_color'] = self.get_role_color()
        result['is_current'] = self.is_current
        
        if include_relations:
            result['vendor'] = self.vendor.to_dict() if self.vendor else None
            result['drawing'] = self.drawing.to_dict() if self.drawing else None
        
        return result