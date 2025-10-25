import os
from app import create_app, db
from app.models.drawing import Drawing
from app.controllers.drawing_controller import DrawingController
from werkzeug.datastructures import FileStorage
from datetime import datetime
from flask import current_app

# 創建 Flask 應用程式實例並推入應用程式上下文
app = create_app(os.getenv('FLASK_CONFIG') or 'default')
app.app_context().push()

def add_sample_drawings():
    """
    將現有的 DWG 檔案作為範例圖檔添加到資料庫中。
    """
    print("開始添加範例圖檔...")
    
    drawing_controller = DrawingController()
    
    # 假設這些檔案已經存在於 storage/drawings 目錄中
    sample_files_data = [
        {
            'drawing_code': 'TSM-P2025-PRT-001-R01',
            'drawing_name': '原點指標,L型',
            'customer_code': 'TSM',
            'project_code': 'P2025',
            'category_code': 'PRT',
            'sequence_number': 1,
            'version_code': 'R01',
            'specifications': '材質: SUS304, 尺寸: 100x50x10mm',
            'usage_description': '用於標示原點的L型指標',
            'file_path_relative': 'TSM-P2025-PRT-001-R01.dwg'
        },
        {
            'drawing_code': 'FOX-R2024-ASM-001-R01',
            'drawing_name': '組裝治具',
            'customer_code': 'FOX',
            'project_code': 'R2024',
            'category_code': 'ASM',
            'sequence_number': 1,
            'version_code': 'R01',
            'specifications': '材質: 鋁合金, 尺寸: 200x150x50mm',
            'usage_description': '用於電子產品組裝的治具',
            'file_path_relative': 'FOX-R2024-ASM-001-R01.dwg'
        },
        {
            'drawing_code': 'MTK-M2024-ASM-001-R01',
            'drawing_name': '馬達固定座',
            'customer_code': 'MTK',
            'project_code': 'M2024',
            'category_code': 'ASM',
            'sequence_number': 1,
            'version_code': 'R01',
            'specifications': '材質: 鋼, 尺寸: 80x80x40mm',
            'usage_description': '用於固定小型馬達',
            'file_path_relative': 'MTK-M2024-ASM-001-R01.dwg'
        }
    ]

    upload_dir = os.path.join(app.root_path, current_app.config['UPLOAD_FOLDER'], 'drawings')

    for data in sample_files_data:
        drawing_code = data['drawing_code']
        
        # 檢查圖檔是否已存在
        existing_drawing = Drawing.get_by_code(drawing_code)
        if existing_drawing:
            print(f"圖檔 {drawing_code} 已存在，將重新生成預覽圖。")
            # 如果圖檔已存在，我們仍然需要確保預覽圖被生成
            # 這裡我們模擬更新操作，以觸發預覽圖生成邏輯
            file_full_path = os.path.join(upload_dir, data['file_path_relative'])
            if os.path.exists(file_full_path):
                with open(file_full_path, 'rb') as f:
                    file_storage = FileStorage(
                        stream=f,
                        filename=data['file_path_relative'],
                        content_type='application/octet-stream'
                    )
                    drawing_controller.update_drawing(
                        drawing_code=drawing_code,
                        data={}, # 不需要更新其他數據
                        file=file_storage
                    )
                    print(f"成功為 {drawing_code} 重新生成預覽圖。")
            else:
                print(f"錯誤: 檔案不存在於路徑 {file_full_path}，無法為圖檔 {drawing_code} 重新生成預覽圖。")
            continue

        file_full_path = os.path.join(upload_dir, data['file_path_relative'])
        
        if not os.path.exists(file_full_path):
            print(f"錯誤: 檔案不存在於路徑 {file_full_path}，無法添加圖檔 {drawing_code}。")
            continue

        # 模擬 FileStorage 物件
        with open(file_full_path, 'rb') as f:
            file_storage = FileStorage(
                stream=f,
                filename=data['file_path_relative'],
                content_type='application/octet-stream' # DWG 檔案的通用內容類型
            )
            
            result = drawing_controller.create_drawing(
                data={
                    'customer_code': data['customer_code'],
                    'project_code': data['project_code'],
                    'category_code': data['category_code'],
                    'sequence_number': data['sequence_number'],
                    'version_code': data['version_code'],
                    'drawing_name': data['drawing_name'],
                    'specifications': data['specifications'],
                    'usage_description': data['usage_description']
                },
                file=file_storage,
                created_by='system_admin' # 假設由系統管理員創建
            )
            
            if result['success']:
                print(f"成功添加圖檔: {drawing_code}")
            else:
                print(f"添加圖檔 {drawing_code} 失敗: {result['errors']}")
    
    print("範例圖檔添加完成。")

if __name__ == '__main__':
    add_sample_drawings()
