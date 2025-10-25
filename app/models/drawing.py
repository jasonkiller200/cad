from app import db
from app.models.base import BaseModel, TimestampMixin, StatusMixin
from app.models.cost import Cost
import os
from flask import current_app # 新增引入 current_app

class Drawing(BaseModel, TimestampMixin, StatusMixin):
    """圖檔模型 - 對應 SDD 3.1.1 圖檔主檔表"""
    __tablename__ = 'drawings'
    
    # 編碼相關
    drawing_code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    drawing_name = db.Column(db.String(200), nullable=False)
    customer_code = db.Column(db.String(10), nullable=False, index=True)
    project_code = db.Column(db.String(10), nullable=False, index=True)
    category_code = db.Column(db.String(10), nullable=False, index=True)
    sequence_number = db.Column(db.Integer, nullable=False)
    version_code = db.Column(db.String(10), nullable=False)
    
    # 規格與用途說明
    specifications = db.Column(db.Text, nullable=True)  # 規格說明
    usage_description = db.Column(db.Text, nullable=True)  # 用途說明
    
    # 檔案相關
    file_path = db.Column(db.String(500), nullable=True)
    preview_image_path = db.Column(db.String(500), nullable=True)
    file_size = db.Column(db.Integer, nullable=True)
    file_type = db.Column(db.String(10), nullable=True)  # dwg, dxf, pdf
    
    # 建立者
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True) # 修改為指向 users.id
    
    # 關聯
    vendors = db.relationship('DrawingVendor', backref='drawing', lazy='dynamic', cascade='all, delete-orphan')
    costs = db.relationship('Cost', backref='drawing', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Drawing {self.drawing_code}>'
    
    @property
    def full_filename(self):
        """完整檔名（包含中文說明）"""
        if self.drawing_name:
            return f"{self.drawing_code}-{self.drawing_name}.{self.file_type or 'dwg'}"
        return f"{self.drawing_code}.{self.file_type or 'dwg'}"
    
    @property
    def file_exists(self):
        """檢查檔案是否存在"""
        if self.file_path:
            return os.path.exists(self.file_path)
        return False
    
    @property
    def preview_exists(self):
        """檢查預覽圖是否存在"""
        if self.preview_image_path:
            # 構建預覽圖的絕對檔案系統路徑
            absolute_path = os.path.join(current_app.static_folder, self.preview_image_path)
            return os.path.exists(absolute_path)
        return False
    
    def get_primary_vendor(self):
        """取得主要廠商"""
        vendor_relation = self.vendors.filter_by(vendor_role='primary', status='active').first()
        return vendor_relation.vendor if vendor_relation else None
    
    def get_secondary_vendors(self):
        """取得協力廠商"""
        vendor_relations = self.vendors.filter_by(vendor_role='secondary', status='active').all()
        return [relation.vendor for relation in vendor_relations]
    
    def get_alternative_vendors(self):
        """取得替代廠商"""
        vendor_relations = self.vendors.filter_by(vendor_role='alternative', status='active').all()
        return [relation.vendor for relation in vendor_relations]
    
    def get_latest_cost(self):
        """取得最新成本記錄"""
        return self.costs.filter_by(status='active').order_by(Cost.created_at.desc()).first()
    
    def get_cost_history(self):
        """取得成本歷史"""
        return self.costs.filter_by(status='active').order_by(Cost.created_at.desc()).all()
    
    @classmethod
    def get_by_code(cls, drawing_code):
        """根據圖檔編碼取得圖檔"""
        return cls.query.filter_by(drawing_code=drawing_code, status='active').first()
    
    @classmethod
    def search(cls, keyword=None, customer_code=None, project_code=None, category_code=None):
        """搜尋圖檔"""
        query = cls.query.filter_by(status='active')
        
        if keyword:
            query = query.filter(
                db.or_(
                    cls.drawing_code.contains(keyword),
                    cls.drawing_name.contains(keyword),
                    cls.specifications.contains(keyword),
                    cls.usage_description.contains(keyword)
                )
            )
        
        if customer_code:
            query = query.filter_by(customer_code=customer_code)
        
        if project_code:
            query = query.filter_by(project_code=project_code)
        
        if category_code:
            query = query.filter_by(category_code=category_code)
        
        return query
    
    @classmethod
    def get_next_sequence(cls, customer_code, project_code, category_code):
        """取得下一個序號"""
        last_drawing = cls.query.filter_by(
            customer_code=customer_code,
            project_code=project_code,
            category_code=category_code
        ).order_by(cls.sequence_number.desc()).first()
        
        if last_drawing:
            return last_drawing.sequence_number + 1
        return 1
    
    @classmethod
    def generate_code(cls, customer_code, project_code, category_code, sequence_number, version_code):
        """生成圖檔編碼"""
        return f"{customer_code}-{project_code}-{category_code}-{sequence_number:03d}-{version_code}"
    
    @classmethod
    def code_exists(cls, drawing_code):
        """檢查編碼是否已存在"""
        return cls.query.filter_by(drawing_code=drawing_code).first() is not None
    
    def update_file_info(self, file_path, file_size, file_type):
        """更新檔案資訊"""
        self.file_path = file_path
        self.file_size = file_size
        self.file_type = file_type
        db.session.commit()
    
    def set_preview_image(self, preview_path):
        """設置預覽圖路徑"""
        self.preview_image_path = preview_path
        db.session.commit()
    
    def to_dict(self, include_relations=False):
        """轉換為字典格式"""
        result = super().to_dict()
        
        # 添加計算欄位
        result['full_filename'] = self.full_filename
        result['file_exists'] = self.file_exists
        result['preview_exists'] = self.preview_exists
        
        if include_relations:
            primary_vendor = self.get_primary_vendor()
            result['primary_vendor'] = primary_vendor.to_dict() if primary_vendor else None
            
            result['secondary_vendors'] = [v.to_dict() for v in self.get_secondary_vendors()]
            result['alternative_vendors'] = [v.to_dict() for v in self.get_alternative_vendors()]
            
            latest_cost = self.get_latest_cost()
            result['latest_cost'] = latest_cost.to_dict() if latest_cost else None
        
        return result