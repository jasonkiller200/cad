"""
圖檔控制器 - 對應 SDD 4.2 圖檔管理系統
處理圖檔的 CRUD 操作和業務邏輯
"""

from flask import current_app
from app import db
from app.models.drawing import Drawing
from app.models.drawing_vendor import DrawingVendor
from app.controllers.code_generator import DrawingCodeGenerator
from app.utils.file_processing import convert_dwg_to_svg, save_uploaded_file
import os

class DrawingController:
    """圖檔業務邏輯控制器"""
    
    def __init__(self):
        self.code_generator = DrawingCodeGenerator()
    
    def create_drawing(self, data, file=None, created_by=None):
        """
        建立新圖檔
        
        Args:
            data: 圖檔資料字典
            file: 上傳的檔案物件
            created_by: 建立者
        
        Returns:
            dict: 操作結果
        """
        
        try:
            # 生成編碼
            code_result = self.code_generator.generate_code(
                data['customer_code'],
                data['project_code'], 
                data['category_code'],
                data.get('sequence_number'),
                data.get('version_code', 'R01')
            )
            
            if not code_result['success']:
                return {
                    'success': False,
                    'errors': code_result['errors'],
                    'drawing': None
                }
            
            drawing_code = code_result['code']
            components = code_result['components']
            
            # 建立圖檔記錄
            drawing = Drawing(
                drawing_code=drawing_code,
                drawing_name=data.get('drawing_name', ''),
                customer_code=components['customer_code'],
                project_code=components['project_code'],
                category_code=components['category_code'],
                sequence_number=components['sequence_number'],
                version_code=components['version_code'],
                specifications=data.get('specifications', ''),
                usage_description=data.get('usage_description', ''),
                created_by=created_by
            )
            
            # 處理檔案上傳
            if file:
                # Determine file extension
                file_extension = os.path.splitext(file.filename)[1].lower()
                
                # Save the drawing file
                upload_folder = current_app.config['UPLOAD_FOLDER']
                drawing_filename = f"{drawing_code}{file_extension}"
                file_path = save_uploaded_file(file, os.path.join(upload_folder, 'drawings'), drawing_filename)
                
                drawing.update_file_info(
                    file_path,
                    os.path.getsize(file_path),
                    file_extension.lstrip('.')
                )
                
                # Generate preview image if it's a DWG file
                if file_extension == '.dwg':
                    # SVG previews should be stored in a web-accessible folder.
                    # We assume PREVIEW_FOLDER is configured to be inside 'app/static/'.
                    preview_folder = current_app.config['PREVIEW_FOLDER']
                    absolute_svg_path = convert_dwg_to_svg(file_path, preview_folder, drawing_code)
                    
                    # The path returned from the utility is the absolute filesystem path.
                    # For web access, we need a path relative to the static folder.
                    if absolute_svg_path:
                        # e.g., 'previews/drawing_code_preview.svg'
                        web_accessible_path = os.path.relpath(absolute_svg_path, current_app.static_folder)
                        # On Windows, relpath can produce backslashes; replace with forward slashes for web URLs.
                        web_accessible_path = web_accessible_path.replace('\\', '/')
                        drawing.set_preview_image(web_accessible_path)
                # For other file types, you might have a different preview generation logic
                # For example, for PDF, you might convert the first page to an image
                # For now, we'll only handle DWG previews.
            
            # 儲存到資料庫
            drawing.save()
            
            return {
                'success': True,
                'errors': [],
                'drawing': drawing,
                'code_components': components
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'errors': [f'建立圖檔時發生錯誤: {str(e)}'],
                'drawing': None
            }
    
    def update_drawing(self, drawing_code, data, file=None):
        """
        更新圖檔資訊
        
        Args:
            drawing_code: 圖檔編碼
            data: 更新資料
            file: 新的檔案物件（可選）
        
        Returns:
            dict: 操作結果
        """
        
        try:
            drawing = Drawing.get_by_code(drawing_code)
            if not drawing:
                return {
                    'success': False,
                    'errors': ['圖檔不存在'],
                    'drawing': None
                }
            
            # 更新基本資訊
            if 'drawing_name' in data:
                drawing.drawing_name = data['drawing_name']
            if 'specifications' in data:
                drawing.specifications = data['specifications']
            if 'usage_description' in data:
                drawing.usage_description = data['usage_description']
            
            # 處理檔案更新
            if file:
                # 刪除舊檔案
                if drawing.file_path and os.path.exists(drawing.file_path):
                    os.remove(drawing.file_path)
                if drawing.preview_image_path and os.path.exists(drawing.preview_image_path):
                    os.remove(drawing.preview_image_path)
                
                # Determine file extension
                file_extension = os.path.splitext(file.filename)[1].lower()
                
                # Save the drawing file
                upload_folder = current_app.config['UPLOAD_FOLDER']
                drawing_filename = f"{drawing_code}{file_extension}"
                file_path = save_uploaded_file(file, os.path.join(upload_folder, 'drawings'), drawing_filename)
                
                drawing.update_file_info(
                    file_path,
                    os.path.getsize(file_path),
                    file_extension.lstrip('.')
                )
                
                # Generate preview image if it's a DWG file
                if file_extension == '.dwg':
                    preview_folder = current_app.config['PREVIEW_FOLDER']
                    preview_path = convert_dwg_to_png(file_path, preview_folder, drawing_code)
                    if preview_path:
                        drawing.set_preview_image(preview_path)
                # For other file types, you might have a different preview generation logic
                # For now, we'll only handle DWG previews.
            
            db.session.commit()
            
            return {
                'success': True,
                'errors': [],
                'drawing': drawing
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'errors': [f'更新圖檔時發生錯誤: {str(e)}'],
                'drawing': None
            }
    
    def delete_drawing(self, drawing_code):
        """
        刪除圖檔
        
        Args:
            drawing_code: 圖檔編碼
        
        Returns:
            dict: 操作結果
        """
        
        try:
            drawing = Drawing.get_by_code(drawing_code)
            if not drawing:
                return {
                    'success': False,
                    'errors': ['圖檔不存在']
                }
            
            # 刪除相關檔案
            if drawing.file_path and os.path.exists(drawing.file_path):
                os.remove(drawing.file_path)
            if drawing.preview_image_path and os.path.exists(drawing.preview_image_path):
                os.remove(drawing.preview_image_path)
            
            # 軟刪除（設為非活躍狀態）
            drawing.status = 'inactive'
            db.session.commit()
            
            return {
                'success': True,
                'errors': []
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'errors': [f'刪除圖檔時發生錯誤: {str(e)}']
            }
    
    def get_drawing_list(self, page=1, per_page=20, filters=None):
        """
        取得圖檔列表
        
        Args:
            page: 頁碼
            per_page: 每頁筆數
            filters: 篩選條件
        
        Returns:
            dict: 分頁結果
        """
        
        query = Drawing.query.filter_by(status='active')
        
        # 應用篩選條件
        if filters:
            if filters.get('keyword'):
                keyword = f"%{filters['keyword']}%"
                query = query.filter(
                    db.or_(
                        Drawing.drawing_code.like(keyword),
                        Drawing.drawing_name.like(keyword),
                        Drawing.specifications.like(keyword),
                        Drawing.usage_description.like(keyword)
                    )
                )
            
            if filters.get('customer_code'):
                query = query.filter_by(customer_code=filters['customer_code'])
            
            if filters.get('project_code'):
                query = query.filter_by(project_code=filters['project_code'])
            
            if filters.get('category_code'):
                query = query.filter_by(category_code=filters['category_code'])
            
            if filters.get('created_by'):
                query = query.filter_by(created_by=filters['created_by'])
        
        # 排序
        query = query.order_by(Drawing.updated_at.desc())
        
        # 分頁
        pagination = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return {
            'drawings': pagination.items,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page,
            'per_page': per_page,
            'has_prev': pagination.has_prev,
            'has_next': pagination.has_next,
            'prev_num': pagination.prev_num,
            'next_num': pagination.next_num
        }
    
    def get_drawing_detail(self, drawing_code):
        """
        取得圖檔詳細資訊
        
        Args:
            drawing_code: 圖檔編碼
        
        Returns:
            dict: 圖檔詳細資訊
        """
        
        drawing = Drawing.get_by_code(drawing_code)
        if not drawing:
            return {
                'success': False,
                'error': '圖檔不存在',
                'drawing': None
            }
        
        # 取得廠商資訊
        primary_vendor = drawing.get_primary_vendor()
        secondary_vendors = drawing.get_secondary_vendors()
        alternative_vendors = drawing.get_alternative_vendors()
        
        # 取得成本資訊
        latest_cost = drawing.get_latest_cost()
        cost_history = drawing.get_cost_history()
        
        return {
            'success': True,
            'drawing': drawing,
            'vendors': {
                'primary': primary_vendor,
                'secondary': secondary_vendors,
                'alternative': alternative_vendors
            },
            'costs': {
                'latest': latest_cost,
                'history': cost_history
            }
        }
    
    def add_vendor_to_drawing(self, drawing_code, vendor_id, role, notes=None):
        """
        為圖檔新增廠商
        
        Args:
            drawing_code: 圖檔編碼
            vendor_id: 廠商ID
            role: 廠商角色 (primary/secondary/alternative)
            notes: 備註
        
        Returns:
            dict: 操作結果
        """
        
        try:
            drawing = Drawing.get_by_code(drawing_code)
            if not drawing:
                return {
                    'success': False,
                    'errors': ['圖檔不存在']
                }
            
            relation = DrawingVendor.add_vendor_relation(
                drawing_code, vendor_id, role, notes
            )
            
            return {
                'success': True,
                'errors': [],
                'relation': relation
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'errors': [f'新增廠商關聯時發生錯誤: {str(e)}']
            }
    
    def remove_vendor_from_drawing(self, drawing_code, vendor_id, role=None):
        """
        移除圖檔的廠商關聯
        
        Args:
            drawing_code: 圖檔編碼
            vendor_id: 廠商ID
            role: 廠商角色（可選）
        
        Returns:
            dict: 操作結果
        """
        
        try:
            count = DrawingVendor.remove_vendor_relation(
                drawing_code, vendor_id, role
            )
            
            return {
                'success': True,
                'errors': [],
                'removed_count': count
            }
            
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'errors': [f'移除廠商關聯時發生錯誤: {str(e)}']
            }
    
    def get_statistics(self):
        """取得圖檔統計資訊"""
        
        from sqlalchemy import func
        
        # 基本統計
        total_drawings = Drawing.query.filter_by(status='active').count()
        
        # 按客戶統計
        customer_stats = db.session.query(
            Drawing.customer_code,
            func.count(Drawing.id).label('count')
        ).filter_by(status='active').group_by(Drawing.customer_code).all()
        
        # 按專案統計
        project_stats = db.session.query(
            Drawing.project_code,
            func.count(Drawing.id).label('count')
        ).filter_by(status='active').group_by(Drawing.project_code).all()
        
        # 按類別統計
        category_stats = db.session.query(
            Drawing.category_code,
            func.count(Drawing.id).label('count')
        ).filter_by(status='active').group_by(Drawing.category_code).all()
        
        # 按建立者統計
        creator_stats = db.session.query(
            Drawing.created_by,
            func.count(Drawing.id).label('count')
        ).filter_by(status='active').group_by(Drawing.created_by).all()
        
        return {
            'total_drawings': total_drawings,
            'by_customer': [{'code': code, 'count': count} for code, count in customer_stats],
            'by_project': [{'code': code, 'count': count} for code, count in project_stats],
            'by_category': [{'code': code, 'count': count} for code, count in category_stats],
            'by_creator': [{'creator': creator, 'count': count} for creator, count in creator_stats]
        }
