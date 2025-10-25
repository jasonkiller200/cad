"""
檔案控制器 - 對應 SDD 4.2.1 檔案上傳流程
處理檔案上傳、儲存、預覽圖生成等功能
"""

import os
import uuid
from flask import current_app
from werkzeug.utils import secure_filename
from PIL import Image
import hashlib

class FileController:
    """檔案處理業務邏輯控制器"""
    
    def __init__(self):
        self.upload_folder = current_app.config.get('UPLOAD_FOLDER')
        self.allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', set())
        self.max_file_size = current_app.config.get('MAX_CONTENT_LENGTH', 50 * 1024 * 1024)
    
    def allowed_file(self, filename):
        """檢查檔案是否允許上傳"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in self.allowed_extensions
    
    def get_file_type(self, filename):
        """取得檔案類型"""
        if '.' in filename:
            return filename.rsplit('.', 1)[1].lower()
        return None
    
    def generate_safe_filename(self, filename, drawing_code):
        """生成安全的檔案名稱"""
        file_ext = self.get_file_type(filename)
        safe_filename = f"{drawing_code}.{file_ext}"
        return secure_filename(safe_filename)
    
    def get_file_hash(self, file_path):
        """計算檔案的MD5雜湊值"""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception:
            return None
    
    def validate_file(self, file):
        """驗證上傳的檔案"""
        errors = []
        
        # 檢查檔案是否存在
        if not file or file.filename == '':
            errors.append('未選擇檔案')
            return errors
        
        # 檢查檔案名稱
        if not self.allowed_file(file.filename):
            allowed_types = ', '.join(self.allowed_extensions)
            errors.append(f'不支援的檔案格式，僅支援: {allowed_types}')
        
        # 檢查檔案大小（如果可以取得的話）
        try:
            file.seek(0, 2)  # 移到檔案末尾
            file_size = file.tell()
            file.seek(0)     # 回到檔案開頭
            
            if file_size > self.max_file_size:
                max_size_mb = self.max_file_size / (1024 * 1024)
                errors.append(f'檔案大小超過限制 ({max_size_mb:.1f}MB)')
        except Exception:
            pass  # 如果無法取得檔案大小，跳過檢查
        
        return errors
    
    def save_drawing_file(self, file, drawing_code):
        """
        儲存圖檔檔案
        
        Args:
            file: 上傳的檔案物件
            drawing_code: 圖檔編碼
        
        Returns:
            dict: 儲存結果
        """
        
        try:
            # 驗證檔案
            errors = self.validate_file(file)
            if errors:
                return {
                    'success': False,
                    'errors': errors,
                    'file_path': None
                }
            
            # 建立儲存目錄
            drawings_dir = os.path.join(self.upload_folder, 'drawings')
            if not os.path.exists(drawings_dir):
                os.makedirs(drawings_dir)
            
            # 生成檔案名稱
            safe_filename = self.generate_safe_filename(file.filename, drawing_code)
            file_path = os.path.join(drawings_dir, safe_filename)
            
            # 如果檔案已存在，產生唯一名稱
            if os.path.exists(file_path):
                name, ext = os.path.splitext(safe_filename)
                counter = 1
                while os.path.exists(file_path):
                    new_filename = f"{name}_{counter}{ext}"
                    file_path = os.path.join(drawings_dir, new_filename)
                    counter += 1
            
            # 儲存檔案
            file.save(file_path)
            
            # 取得檔案資訊
            file_size = os.path.getsize(file_path)
            file_type = self.get_file_type(file.filename)
            file_hash = self.get_file_hash(file_path)
            
            return {
                'success': True,
                'errors': [],
                'file_path': file_path,
                'file_size': file_size,
                'file_type': file_type,
                'file_hash': file_hash
            }
            
        except Exception as e:
            return {
                'success': False,
                'errors': [f'儲存檔案時發生錯誤: {str(e)}'],
                'file_path': None
            }
    
    def generate_preview(self, file_path):
        """
        生成預覽圖
        
        Args:
            file_path: 圖檔檔案路徑
        
        Returns:
            dict: 預覽圖生成結果
        """
        
        try:
            # 建立預覽圖目錄
            previews_dir = os.path.join(self.upload_folder, 'previews')
            if not os.path.exists(previews_dir):
                os.makedirs(previews_dir)
            
            # 取得檔案名稱（不含副檔名）
            filename = os.path.basename(file_path)
            name_without_ext = os.path.splitext(filename)[0]
            preview_filename = f"{name_without_ext}_preview.png"
            preview_path = os.path.join(previews_dir, preview_filename)
            
            # 根據檔案類型生成預覽圖
            file_ext = self.get_file_type(file_path)
            
            if file_ext in ['png', 'jpg', 'jpeg', 'gif', 'bmp']:
                # 如果是圖片檔案，直接縮放
                success = self._generate_image_preview(file_path, preview_path)
            elif file_ext in ['dwg', 'dxf']:
                # 如果是CAD檔案，嘗試提取縮圖或使用預設圖片
                success = self._generate_cad_preview(file_path, preview_path)
            elif file_ext == 'pdf':
                # 如果是PDF檔案，轉換第一頁
                success = self._generate_pdf_preview(file_path, preview_path)
            else:
                # 使用預設預覽圖
                success = self._generate_default_preview(preview_path, file_ext)
            
            if success:
                return {
                    'success': True,
                    'errors': [],
                    'preview_path': preview_path
                }
            else:
                return {
                    'success': False,
                    'errors': ['生成預覽圖失敗'],
                    'preview_path': None
                }
                
        except Exception as e:
            return {
                'success': False,
                'errors': [f'生成預覽圖時發生錯誤: {str(e)}'],
                'preview_path': None
            }
    
    def _generate_image_preview(self, file_path, preview_path, size=(300, 300)):
        """生成圖片預覽圖"""
        try:
            with Image.open(file_path) as img:
                # 轉換為RGB模式（如果需要）
                if img.mode in ('RGBA', 'LA', 'P'):
                    img = img.convert('RGB')
                
                # 等比例縮放
                img.thumbnail(size, Image.Resampling.LANCZOS)
                
                # 建立白色背景
                background = Image.new('RGB', size, (255, 255, 255))
                
                # 將縮放後的圖片置中
                offset = ((size[0] - img.size[0]) // 2, (size[1] - img.size[1]) // 2)
                background.paste(img, offset)
                
                # 儲存預覽圖
                background.save(preview_path, 'PNG')
                
            return True
        except Exception:
            return False
    
    def _generate_cad_preview(self, file_path, preview_path):
        """生成CAD檔案預覽圖"""
        # 目前使用預設圖片
        # 未來可以整合 AutoCAD API 或其他CAD檔案處理庫
        return self._generate_default_preview(preview_path, 'dwg')
    
    def _generate_pdf_preview(self, file_path, preview_path):
        """生成PDF預覽圖"""
        # 需要安裝 pdf2image 庫
        try:
            from pdf2image import convert_from_path
            pages = convert_from_path(file_path, first_page=1, last_page=1)
            if pages:
                page = pages[0]
                page.thumbnail((300, 300), Image.Resampling.LANCZOS)
                page.save(preview_path, 'PNG')
                return True
        except ImportError:
            # 如果沒有安裝 pdf2image，使用預設圖片
            pass
        except Exception:
            pass
        
        return self._generate_default_preview(preview_path, 'pdf')
    
    def _generate_default_preview(self, preview_path, file_type):
        """生成預設預覽圖"""
        try:
            # 建立預設預覽圖
            size = (300, 300)
            background_color = (240, 240, 240)
            text_color = (100, 100, 100)
            
            img = Image.new('RGB', size, background_color)
            
            # 如果有安裝 PIL 的字型支援，可以添加文字
            try:
                from PIL import ImageDraw, ImageFont
                draw = ImageDraw.Draw(img)
                
                # 取得預設字型
                try:
                    font = ImageFont.truetype("arial.ttf", 24)
                except OSError:
                    font = ImageFont.load_default()
                
                # 添加檔案類型文字
                file_type_upper = file_type.upper()
                
                # 計算文字位置（置中）
                bbox = draw.textbbox((0, 0), file_type_upper, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                text_x = (size[0] - text_width) // 2
                text_y = (size[1] - text_height) // 2
                
                draw.text((text_x, text_y), file_type_upper, fill=text_color, font=font)
                
            except ImportError:
                pass
            
            # 儲存預設預覽圖
            img.save(preview_path, 'PNG')
            return True
            
        except Exception:
            return False
    
    def delete_file(self, file_path):
        """刪除檔案"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False
    
    def get_file_info(self, file_path):
        """取得檔案資訊"""
        try:
            if not os.path.exists(file_path):
                return None
            
            stat = os.stat(file_path)
            
            return {
                'file_path': file_path,
                'file_name': os.path.basename(file_path),
                'file_size': stat.st_size,
                'file_type': self.get_file_type(file_path),
                'created_time': stat.st_ctime,
                'modified_time': stat.st_mtime
            }
            
        except Exception:
            return None