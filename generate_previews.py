import os
from app import create_app, db
from app.models.drawing import Drawing
from app.utils.file_processing import convert_dwg_to_png
from flask import current_app

# 創建 Flask 應用程式實例並推入應用程式上下文
app = create_app(os.getenv('FLASK_CONFIG') or 'default')
app.app_context().push()

def generate_all_dwg_previews():
    """
    遍歷所有現有的 DWG 檔案，並為其生成預覽圖。
    """
    print("開始為所有現有 DWG 檔案生成預覽圖...")
    
    all_drawings = Drawing.query.all() # 獲取所有圖檔，以便檢查檔案類型
    
    if not all_drawings:
        print("資料庫中沒有找到任何圖檔記錄。")
        return

    dwg_found = False
    preview_folder = current_app.config['PREVIEW_FOLDER']
    
    for drawing in all_drawings:
        dwg_path = drawing.file_path
        drawing_code = drawing.drawing_code
        file_type = drawing.file_type
        
        print(f"檢查圖檔: {drawing_code}, 類型: {file_type}, 路徑: {dwg_path}")

        if file_type == 'dwg' and dwg_path and os.path.exists(dwg_path):
            dwg_found = True
            print(f"正在處理 DWG 圖檔: {drawing_code} ({dwg_path})...")
            
            if not drawing.preview_image_path or not os.path.exists(drawing.preview_image_path):
                preview_path = convert_dwg_to_png(dwg_path, preview_folder, drawing_code)
                
                if preview_path:
                    drawing.set_preview_image(preview_path)
                    db.session.commit()
                    print(f"成功為 {drawing_code} 生成預覽圖: {preview_path}")
                else:
                    print(f"為 {drawing_code} 生成預覽圖失敗。")
            else:
                print(f"圖檔 {drawing_code} 已有預覽圖，跳過。")
        elif file_type == 'dwg' and not dwg_path:
            print(f"圖檔 {drawing_code} 是 DWG 類型但沒有檔案路徑。")
        elif file_type == 'dwg' and dwg_path and not os.path.exists(dwg_path):
            print(f"圖檔 {drawing_code} 是 DWG 類型但檔案不存在於路徑: {dwg_path}")
            
    if not dwg_found:
        print("沒有找到任何有效的 DWG 檔案需要生成預覽圖。")
            
    print("所有圖檔的預覽圖生成檢查完成。")

if __name__ == '__main__':
    generate_all_dwg_previews()
