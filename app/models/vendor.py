from app import db
from app.models.base import BaseModel, TimestampMixin, StatusMixin
import json

class Vendor(BaseModel, TimestampMixin, StatusMixin):
    """廠商模型 - 對應 SDD 3.1.2 廠商主檔表"""
    __tablename__ = 'vendors'
    
    # 基本資訊
    vendor_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    vendor_name = db.Column(db.String(200), nullable=False, index=True)
    
    # 聯絡資訊
    contact_person = db.Column(db.String(100), nullable=True)
    phone = db.Column(db.String(50), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    address = db.Column(db.Text, nullable=True)
    
    # 專業能力
    specialties = db.Column(db.Text, nullable=True)  # JSON格式儲存加工專長
    rating = db.Column(db.String(5), default='C', nullable=False)  # A/B/C級評等
    
    # 關聯
    drawings = db.relationship('DrawingVendor', backref='vendor', lazy='dynamic')
    costs = db.relationship('Cost', backref='vendor', lazy='dynamic')
    
    def __repr__(self):
        return f'<Vendor {self.vendor_code}: {self.vendor_name}>'
    
    def set_specialties(self, specialties_list):
        """設置加工專長"""
        if isinstance(specialties_list, list):
            self.specialties = json.dumps(specialties_list, ensure_ascii=False)
        else:
            self.specialties = specialties_list
    
    def get_specialties(self):
        """取得加工專長列表"""
        if self.specialties:
            try:
                return json.loads(self.specialties)
            except json.JSONDecodeError:
                return [self.specialties]  # 向後相容文字格式
        return []
    
    def add_specialty(self, specialty):
        """新增專長"""
        specialties = self.get_specialties()
        if specialty not in specialties:
            specialties.append(specialty)
            self.set_specialties(specialties)
    
    def remove_specialty(self, specialty):
        """移除專長"""
        specialties = self.get_specialties()
        if specialty in specialties:
            specialties.remove(specialty)
            self.set_specialties(specialties)
    
    def has_specialty(self, specialty):
        """檢查是否有特定專長"""
        return specialty in self.get_specialties()
    
    def get_rating_display(self):
        """取得評等顯示文字"""
        rating_map = {
            'A': 'A級 - 優秀廠商',
            'B': 'B級 - 良好廠商',
            'C': 'C級 - 一般廠商'
        }
        return rating_map.get(self.rating, self.rating)
    
    def is_grade_a(self):
        """是否為A級廠商"""
        return self.rating == 'A'
    
    def is_grade_b(self):
        """是否為B級廠商"""
        return self.rating == 'B'
    
    def is_grade_c(self):
        """是否為C級廠商"""
        return self.rating == 'C'
    
    def get_primary_drawings(self):
        """取得作為主要廠商的圖檔"""
        from app.models.drawing_vendor import DrawingVendor
        relations = self.drawings.filter_by(vendor_role='primary', status='active').all()
        return [relation.drawing for relation in relations]
    
    def get_drawing_count(self):
        """取得相關圖檔數量"""
        return self.drawings.filter_by(status='active').count()
    
    def get_cost_records_count(self):
        """取得成本記錄數量"""
        return self.costs.filter_by(status='active').count()
    
    def get_average_cost(self):
        """取得平均報價"""
        from sqlalchemy import func
        from app.models.cost import Cost
        
        result = db.session.query(func.avg(Cost.quote_amount)).filter_by(
            vendor_id=self.id, status='active'
        ).scalar()
        
        return float(result) if result else 0.0
    
    @classmethod
    def get_by_code(cls, vendor_code):
        """根據廠商代碼取得廠商"""
        return cls.query.filter_by(vendor_code=vendor_code, status='active').first()
    
    @classmethod
    def search(cls, keyword=None, rating=None, specialty=None):
        """搜尋廠商"""
        query = cls.query.filter_by(status='active')
        
        if keyword:
            query = query.filter(
                db.or_(
                    cls.vendor_code.contains(keyword),
                    cls.vendor_name.contains(keyword),
                    cls.contact_person.contains(keyword)
                )
            )
        
        if rating:
            query = query.filter_by(rating=rating)
        
        if specialty:
            query = query.filter(cls.specialties.contains(specialty))
        
        return query
    
    @classmethod
    def get_by_rating(cls, rating):
        """根據評等取得廠商"""
        return cls.query.filter_by(rating=rating, status='active').all()
    
    @classmethod
    def get_available_specialties(cls):
        """取得所有可用的專長類型"""
        # 預定義的專長類型
        return [
            'CNC加工',
            '車床加工',
            '銑床加工', 
            '磨床加工',
            '沖壓加工',
            '鑄造加工',
            '鍛造加工',
            '焊接加工',
            '表面處理',
            '熱處理',
            '線切割',
            '放電加工',
            '雷射切割',
            '水刀切割'
        ]
    
    @classmethod
    def generate_vendor_code(cls, vendor_name):
        """生成廠商代碼"""
        # 取廠商名稱前三個字作為基礎
        import re
        
        # 移除非中英文字元
        clean_name = re.sub(r'[^\u4e00-\u9fff\w]', '', vendor_name)
        
        if len(clean_name) >= 3:
            base_code = clean_name[:3].upper()
        else:
            base_code = clean_name.upper().ljust(3, 'X')
        
        # 檢查是否重複，如果重複則添加數字
        counter = 1
        vendor_code = base_code
        
        while cls.query.filter_by(vendor_code=vendor_code).first():
            vendor_code = f"{base_code}{counter:02d}"
            counter += 1
        
        return vendor_code
    
    def to_dict(self, include_stats=False):
        """轉換為字典格式"""
        result = super().to_dict()
        
        # 添加專長列表
        result['specialties_list'] = self.get_specialties()
        result['rating_display'] = self.get_rating_display()
        
        if include_stats:
            result['drawing_count'] = self.get_drawing_count()
            result['cost_records_count'] = self.get_cost_records_count()
            result['average_cost'] = self.get_average_cost()
        
        return result