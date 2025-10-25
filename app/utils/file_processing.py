import os
from PIL import Image
import io
import subprocess
from flask import current_app
from pyautocad import Autocad, APoint
from ezdxf.filemanagement import readfile
from ezdxf.addons.drawing import RenderContext, Frontend, layout, svg, matplotlib as ezdxf_matplotlib_backend
import matplotlib.pyplot as plt
import time

def convert_dwg_to_png(dwg_path, output_folder, drawing_code):
    """
    Converts a DWG file to a PNG image by first converting to DXF using pyautocad,
    then rendering the DXF to PNG using ezdxf.

    Args:
        dwg_path (str): The path to the input DWG file.
        output_folder (str): The folder where the PNG preview will be saved.
        drawing_code (str): The drawing code to use for the output filename.

    Returns:
        str or None: The path to the generated PNG file, or None if conversion fails.
    """
    try:
        # 確保輸出目錄存在
        os.makedirs(output_folder, exist_ok=True)
        
        output_filename = f"{drawing_code}_preview.png"
        output_path = os.path.join(output_folder, output_filename)
        
        dxf_temp_path = os.path.join(output_folder, f"{drawing_code}_temp.dxf")

        # 1. 使用 pyautocad 將 DWG 另存為 DXF
        acad = Autocad(create_if_not_exists=True)
        print(f"已連接到 AutoCAD 應用程式: {acad.doc.Name}")

        # 開啟 DWG 檔案
        acad.doc.Open(dwg_path)
        print(f"已開啟 DWG 檔案: {dwg_path}")

        # 另存為 DXF
        acad.doc.SaveAs(dxf_temp_path, 60) # 60 是 ac2018_dxf 格式
        print(f"已將 DWG 另存為 DXF: {dxf_temp_path}")
        
        # 關閉 DWG 檔案 (不儲存變更)
        acad.doc.Close(False)
        print(f"已關閉 DWG 檔案: {dwg_path}")

        # 2. 使用 ezdxf 將 DXF 轉換為 PNG
        if os.path.exists(dxf_temp_path):
            doc = readfile(dxf_temp_path)
            msp = doc.modelspace()

            # 為了避免 matplotlib 的複雜性，直接使用 ezdxf 的繪圖功能
            # 這裡我們將直接使用 ezdxf_matplotlib_backend.qsave 函式
            # 它會直接將 DXF 內容繪製到指定的檔案路徑
            ezdxf_matplotlib_backend.qsave(msp, output_path, dpi=300)
            
            # 由於 qsave 會直接儲存，不需要再呼叫 fig.savefig 和 plt.close
            # 確保檔案已生成
            if not os.path.exists(output_path):
                raise Exception(f"ezdxf_matplotlib_backend.qsave 未能生成檔案: {output_path}")
            
            print(f"成功從 DXF 生成預覽圖: {output_path}")
            os.remove(dxf_temp_path) # 刪除臨時 DXF 檔案
            return output_path
        else:
            print(f"錯誤: DXF 臨時檔案未生成: {dxf_temp_path}")
            return None

    except Exception as e:
        print(f"Error converting DWG to PNG for {dwg_path} using pyautocad and ezdxf: {e}")
        return None

def convert_dwg_to_svg(dwg_path, output_folder, drawing_code):
    """將 DWG 檔案轉換為 SVG 格式 (使用 ODA File Converter)"""
    # 定義輸入、輸出和暫存路徑
    input_dir = os.path.dirname(dwg_path)
    # 暫存的 DXF 檔案會與來源 DWG 放在一起
    dxf_temp_path = os.path.join(input_dir, f"{drawing_code}.dxf")
    
    try:
        os.makedirs(output_folder, exist_ok=True)
        output_filename = f"{drawing_code}_preview.svg"
        output_path = os.path.join(output_folder, output_filename)

        print(f"開始使用 ODA 轉換 DWG 到 SVG: {dwg_path}")

        # 步驟 1: 使用 ODA File Converter 將 DWG 轉為 DXF
        oda_path = current_app.config['ODA_FILE_CONVERTER_PATH']
        if not os.path.exists(oda_path):
            raise FileNotFoundError(f"ODA File Converter not found at: {oda_path}")

        file_filter = os.path.basename(dwg_path)
        
        cmd = [
            oda_path,
            input_dir,
            input_dir, # DXF 輸出目錄與輸入目錄相同
            "ACAD2018",
            "DXF",
            "0", # Recurse
            "1", # Audit
            file_filter
        ]

        current_app.logger.info(f"Executing ODA command: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=False)

        # Mitigate potential race condition: wait a moment for the filesystem to catch up.
        time.sleep(2)

        if result.returncode != 0 or not os.path.exists(dxf_temp_path):
            error_message = f"ODA 轉換失敗. Code: {result.returncode}\nStdout: {result.stdout}\nStderr: {result.stderr}"
            raise Exception(error_message)
        
        print(f"已透過 ODA 轉換為暫存 DXF: {dxf_temp_path}")

        # 步驟 2: 使用 ezdxf 將 DXF 轉換為 SVG
        doc = readfile(dxf_temp_path)
        msp = doc.modelspace()
        
        backend = svg.SVGBackend()
        Frontend(RenderContext(doc), backend).draw_layout(msp)
        svg_content = backend.get_string(layout.Page(0, 0))

        if not svg_content.strip():
            raise Exception("SVG content is empty after ezdxf conversion.")

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(svg_content)
        
        print(f"成功生成 SVG 檔案: {output_path}")
        return output_path

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        current_app.logger.error(f"轉換 DWG 到 SVG 失敗: {str(e)}\n{error_details}")
        return None
    finally:
        # 清理臨時 DXF 檔案
        if os.path.exists(dxf_temp_path):
            try:
                os.remove(dxf_temp_path)
                print(f"已清理暫存 DXF 檔案: {dxf_temp_path}")
            except OSError as rm_err:
                print(f"清理暫存 DXF 檔案失敗: {rm_err}")

def save_uploaded_file(file_storage, upload_folder, filename):
    """
    Saves an uploaded file to the specified folder.

    Args:
        file_storage (FileStorage): The uploaded file object from Flask.
        upload_folder (str): The directory to save the file.
        filename (str): The desired filename.

    Returns:
        str: The full path to the saved file.
    """
    os.makedirs(upload_folder, exist_ok=True)
    file_path = os.path.join(upload_folder, filename)
    file_storage.save(file_path)
    return file_path
