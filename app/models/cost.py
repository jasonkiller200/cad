from app import db
from app.models.base import BaseModel, TimestampMixin, StatusMixin
from datetime import datetime, date

class Cost(BaseModel, TimestampMixin, StatusMixin):
    """成本記錄模型 - 對應 SDD 3.1.4 成本記錄表"""
    __tablename__ = 'cost_records'
    
    # 關聯
    drawing_code = db.Column(db.String(50), db.ForeignKey('drawings.drawing_code'), nullable=False, index=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendors.id'), nullable=False, index=True)
    
    # 成本資訊
    quote_amount = db.Column(db.Numeric(12, 2), nullable=True)      # 報價金額
    actual_cost = db.Column(db.Numeric(12, 2), nullable=True)       # 實際成本
    target_cost = db.Column(db.Numeric(12, 2), nullable=True)       # 目標成本
    
    # 報價相關
    quote_date = db.Column(db.Date, nullable=True)
    quote_valid_until = db.Column(db.Date, nullable=True)
    
    # 其他資訊
    notes = db.Column(db.Text, nullable=True)
    created_by = db.Column(db.String(50), db.ForeignKey('users.username'), nullable=True)
    
    def __repr__(self):
        return f'<Cost {self.drawing_code} - {self.vendor.vendor_name if self.vendor else "Unknown"}>'
    
    @property
    def cost_variance(self):
        """成本差異（實際成本 vs 目標成本）"""
        if self.actual_cost and self.target_cost:
            return float(self.actual_cost) - float(self.target_cost)
        return None
    
    @property
    def cost_variance_percentage(self):
        """成本差異百分比"""
        if self.actual_cost and self.target_cost and self.target_cost > 0:
            variance = self.cost_variance
            return (variance / float(self.target_cost)) * 100
        return None
    
    @property
    def quote_variance(self):
        """報價差異（實際成本 vs 報價）"""
        if self.actual_cost and self.quote_amount:
            return float(self.actual_cost) - float(self.quote_amount)
        return None
    
    @property
    def quote_variance_percentage(self):
        """報價差異百分比"""
        if self.actual_cost and self.quote_amount and self.quote_amount > 0:
            variance = self.quote_variance
            return (variance / float(self.quote_amount)) * 100
        return None
    
    @property
    def is_over_budget(self):
        """是否超出預算"""
        if self.cost_variance:
            return self.cost_variance > 0
        return False
    
    @property
    def is_quote_valid(self):
        """報價是否仍有效"""
        if self.quote_valid_until:
            return date.today() <= self.quote_valid_until
        return True  # 如果沒有設定有效期限，假設仍有效
    
    @property
    def cost_status(self):
        """成本狀態"""
        if not self.actual_cost or not self.target_cost:
            return 'unknown'
        
        variance_pct = self.cost_variance_percentage
        if variance_pct is None:
            return 'unknown'
        
        if variance_pct <= -5:
            return 'under_budget'  # 節省超過5%
        elif variance_pct <= 5:
            return 'on_budget'     # 在預算範圍內(±5%)
        else:
            return 'over_budget'   # 超出預算超過5%
    
    def get_cost_status_display(self):
        """取得成本狀態顯示文字"""
        status_map = {
            'under_budget': '節省成本',
            'on_budget': '符合預算',
            'over_budget': '超出預算',
            'unknown': '待確認'
        }
        return status_map.get(self.cost_status, '未知')
    
    def get_cost_status_color(self):
        """取得成本狀態顏色"""
        color_map = {
            'under_budget': 'success',  # 綠色
            'on_budget': 'info',        # 藍色
            'over_budget': 'danger',    # 紅色
            'unknown': 'secondary'      # 灰色
        }
        return color_map.get(self.cost_status, 'secondary')
    
    @classmethod
    def get_by_drawing(cls, drawing_code):
        """取得特定圖檔的所有成本記錄"""
        return cls.query.filter_by(drawing_code=drawing_code, status='active').all()
    
    @classmethod
    def get_by_vendor(cls, vendor_id):
        """取得特定廠商的所有成本記錄"""
        return cls.query.filter_by(vendor_id=vendor_id, status='active').all()
    
    @classmethod
    def get_latest_by_drawing(cls, drawing_code):
        """取得特定圖檔的最新成本記錄"""
        return cls.query.filter_by(
            drawing_code=drawing_code, 
            status='active'
        ).order_by(cls.created_at.desc()).first()
    
    @classmethod
    def get_quote_history(cls, drawing_code, vendor_id=None):
        """取得報價歷史"""
        query = cls.query.filter_by(drawing_code=drawing_code, status='active')
        
        if vendor_id:
            query = query.filter_by(vendor_id=vendor_id)
        
        return query.order_by(cls.quote_date.desc()).all()
    
    @classmethod
    def get_cost_summary(cls, start_date=None, end_date=None):
        """取得成本統計摘要"""
        from sqlalchemy import func
        
        query = cls.query.filter_by(status='active')
        
        if start_date:
            query = query.filter(cls.created_at >= start_date)
        if end_date:
            query = query.filter(cls.created_at <= end_date)
        
        # 計算統計資料
        total_records = query.count()
        
        # 報價統計
        quote_stats = query.with_entities(
            func.count(cls.quote_amount).label('quote_count'),
            func.avg(cls.quote_amount).label('avg_quote'),
            func.min(cls.quote_amount).label('min_quote'),
            func.max(cls.quote_amount).label('max_quote'),
            func.sum(cls.quote_amount).label('total_quote')
        ).first()
        
        # 實際成本統計
        actual_stats = query.with_entities(
            func.count(cls.actual_cost).label('actual_count'),
            func.avg(cls.actual_cost).label('avg_actual'),
            func.min(cls.actual_cost).label('min_actual'),
            func.max(cls.actual_cost).label('max_actual'),
            func.sum(cls.actual_cost).label('total_actual')
        ).first()
        
        return {
            'total_records': total_records,
            'quote_stats': {
                'count': quote_stats.quote_count or 0,
                'average': float(quote_stats.avg_quote) if quote_stats.avg_quote else 0,
                'minimum': float(quote_stats.min_quote) if quote_stats.min_quote else 0,
                'maximum': float(quote_stats.max_quote) if quote_stats.max_quote else 0,
                'total': float(quote_stats.total_quote) if quote_stats.total_quote else 0
            },
            'actual_stats': {
                'count': actual_stats.actual_count or 0,
                'average': float(actual_stats.avg_actual) if actual_stats.avg_actual else 0,
                'minimum': float(actual_stats.min_actual) if actual_stats.min_actual else 0,
                'maximum': float(actual_stats.max_actual) if actual_stats.max_actual else 0,
                'total': float(actual_stats.total_actual) if actual_stats.total_actual else 0
            }
        }
    
    def to_dict(self, include_relations=False):
        """轉換為字典格式"""
        result = super().to_dict()
        
        # 轉換 Decimal 為 float
        if self.quote_amount:
            result['quote_amount'] = float(self.quote_amount)
        if self.actual_cost:
            result['actual_cost'] = float(self.actual_cost)
        if self.target_cost:
            result['target_cost'] = float(self.target_cost)
        
        # 添加計算欄位
        result['cost_variance'] = self.cost_variance
        result['cost_variance_percentage'] = self.cost_variance_percentage
        result['quote_variance'] = self.quote_variance
        result['quote_variance_percentage'] = self.quote_variance_percentage
        result['is_over_budget'] = self.is_over_budget
        result['is_quote_valid'] = self.is_quote_valid
        result['cost_status'] = self.cost_status
        result['cost_status_display'] = self.get_cost_status_display()
        result['cost_status_color'] = self.get_cost_status_color()
        
        if include_relations:
            result['vendor'] = self.vendor.to_dict() if self.vendor else None
            result['drawing'] = self.drawing.to_dict() if self.drawing else None
        
        return result