"""
圖檔編碼生成器 - 對應 SDD 4.1 圖檔編碼生成器
實現標準化的圖檔編碼生成邏輯
"""

from app.models.drawing import Drawing
from flask import current_app
import re

class DrawingCodeGenerator:
    """圖檔編碼生成器"""
    
    def __init__(self):
        self.customer_codes = current_app.config.get('CUSTOMER_CODES', {})
        self.project_codes = current_app.config.get('PROJECT_CODES', {})
        self.category_codes = current_app.config.get('CATEGORY_CODES', {})
    
    def validate_components(self, customer_code, project_code, category_code, version_code):
        """驗證編碼組件"""
        errors = []
        
        # 驗證客戶代碼
        if not customer_code:
            errors.append("客戶代碼不能為空")
        elif customer_code not in self.customer_codes:
            errors.append(f"無效的客戶代碼: {customer_code}")
        
        # 驗證專案代碼
        if not project_code:
            errors.append("專案代碼不能為空")
        elif project_code not in self.project_codes:
            errors.append(f"無效的專案代碼: {project_code}")
        
        # 驗證類別代碼
        if not category_code:
            errors.append("類別代碼不能為空")
        elif category_code not in self.category_codes:
            errors.append(f"無效的類別代碼: {category_code}")
        
        # 驗證版本代碼
        if not version_code:
            errors.append("版本代碼不能為空")
        elif not re.match(r'^[RDTA]\d{2}$', version_code):
            errors.append("版本代碼格式錯誤，應為 R01、D01、A01 或 T01 格式")
        
        return errors
    
    def get_next_sequence(self, customer_code, project_code, category_code):
        """取得下一個可用序號"""
        return Drawing.get_next_sequence(customer_code, project_code, category_code)
    
    def generate_code(self, customer_code, project_code, category_code, 
                     sequence_number=None, version_code='R01'):
        """
        生成圖檔編碼
        
        Args:
            customer_code: 客戶代碼 (如: TSM)
            project_code: 專案代碼 (如: P2025)
            category_code: 類別代碼 (如: ASM)
            sequence_number: 序號 (如果未提供則自動取得下一個)
            version_code: 版本代碼 (預設: R01)
        
        Returns:
            dict: {
                'success': bool,
                'code': str,
                'errors': list,
                'components': dict
            }
        """
        
        # 驗證輸入參數
        errors = self.validate_components(customer_code, project_code, category_code, version_code)
        
        if errors:
            return {
                'success': False,
                'code': None,
                'errors': errors,
                'components': None
            }
        
        # 取得序號
        if sequence_number is None:
            sequence_number = self.get_next_sequence(customer_code, project_code, category_code)
        
        # 驗證序號
        if not isinstance(sequence_number, int) or sequence_number < 1 or sequence_number > 999:
            return {
                'success': False,
                'code': None,
                'errors': ['序號必須是 1-999 之間的整數'],
                'components': None
            }
        
        # 生成編碼
        code = Drawing.generate_code(
            customer_code, project_code, category_code, 
            sequence_number, version_code
        )
        
        # 檢查重複
        if Drawing.code_exists(code):
            return {
                'success': False,
                'code': code,
                'errors': [f'編碼 {code} 已存在'],
                'components': None
            }
        
        # 組件資訊
        components = {
            'customer_code': customer_code,
            'customer_name': self.customer_codes.get(customer_code),
            'project_code': project_code,
            'project_name': self.project_codes.get(project_code),
            'category_code': category_code,
            'category_name': self.category_codes.get(category_code),
            'sequence_number': sequence_number,
            'sequence_formatted': f"{sequence_number:03d}",
            'version_code': version_code,
            'version_name': self.get_version_name(version_code)
        }
        
        return {
            'success': True,
            'code': code,
            'errors': [],
            'components': components
        }
    
    def get_version_name(self, version_code):
        """取得版本名稱"""
        version_map = {
            'R': '正式版本',
            'D': '草稿版本',
            'A': '審核版本',
            'T': '測試版本'
        }
        
        if len(version_code) >= 1:
            prefix = version_code[0]
            number = version_code[1:] if len(version_code) > 1 else '01'
            return f"{version_map.get(prefix, '未知')} {number}"
        
        return version_code
    
    def parse_code(self, drawing_code):
        """
        解析圖檔編碼
        
        Args:
            drawing_code: 圖檔編碼 (如: TSM-P2025-ASM-001-R01)
        
        Returns:
            dict: 解析結果
        """
        
        # 驗證編碼格式
        pattern = r'^([A-Z]{3})-([A-Z0-9]{5})-([A-Z]{3})-(\d{3})-([RDTA]\d{2})$'
        match = re.match(pattern, drawing_code)
        
        if not match:
            return {
                'success': False,
                'error': '編碼格式錯誤',
                'components': None
            }
        
        customer_code, project_code, category_code, sequence_str, version_code = match.groups()
        sequence_number = int(sequence_str)
        
        components = {
            'customer_code': customer_code,
            'customer_name': self.customer_codes.get(customer_code, '未知客戶'),
            'project_code': project_code,
            'project_name': self.project_codes.get(project_code, '未知專案'),
            'category_code': category_code,
            'category_name': self.category_codes.get(category_code, '未知類別'),
            'sequence_number': sequence_number,
            'sequence_formatted': sequence_str,
            'version_code': version_code,
            'version_name': self.get_version_name(version_code)
        }
        
        return {
            'success': True,
            'error': None,
            'components': components
        }
    
    def suggest_next_version(self, drawing_code):
        """建議下一個版本編碼"""
        parsed = self.parse_code(drawing_code)
        
        if not parsed['success']:
            return None
        
        components = parsed['components']
        current_version = components['version_code']
        
        # 提取版本類型和數字
        version_type = current_version[0]
        version_number = int(current_version[1:])
        
        # 建議下一個版本
        next_number = version_number + 1
        if next_number > 99:
            return None  # 版本號超出範圍
        
        next_version = f"{version_type}{next_number:02d}"
        
        # 生成新的編碼
        new_code = Drawing.generate_code(
            components['customer_code'],
            components['project_code'],
            components['category_code'],
            components['sequence_number'],
            next_version
        )
        
        return {
            'current_version': current_version,
            'next_version': next_version,
            'new_code': new_code
        }
    
    def batch_generate(self, base_info, count=1):
        """
        批次生成編碼
        
        Args:
            base_info: 基礎資訊 {customer_code, project_code, category_code, version_code}
            count: 生成數量
        
        Returns:
            list: 生成的編碼列表
        """
        
        results = []
        start_sequence = self.get_next_sequence(
            base_info['customer_code'], 
            base_info['project_code'], 
            base_info['category_code']
        )
        
        for i in range(count):
            sequence = start_sequence + i
            result = self.generate_code(
                base_info['customer_code'],
                base_info['project_code'],
                base_info['category_code'],
                sequence,
                base_info.get('version_code', 'R01')
            )
            results.append(result)
        
        return results
    
    def get_available_codes(self):
        """取得可用的編碼選項"""
        return {
            'customers': [
                {'code': code, 'name': name} 
                for code, name in self.customer_codes.items()
            ],
            'projects': [
                {'code': code, 'name': name} 
                for code, name in self.project_codes.items()
            ],
            'categories': [
                {'code': code, 'name': name} 
                for code, name in self.category_codes.items()
            ],
            'versions': [
                {'code': 'R01', 'name': '正式版本 01'},
                {'code': 'D01', 'name': '草稿版本 01'},
                {'code': 'A01', 'name': '審核版本 01'},
                {'code': 'T01', 'name': '測試版本 01'}
            ]
        }