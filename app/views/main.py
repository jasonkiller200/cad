"""
主要路由 - 首頁和儀表板
"""

from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app.controllers.drawing_controller import DrawingController
from app.controllers.code_generator import DrawingCodeGenerator
from flask import send_from_directory
import os

bp = Blueprint('main', __name__)

@bp.route('/')
@bp.route('/index')
@login_required
def index():
    """首頁儀表板"""
    drawing_controller = DrawingController()
    code_generator = DrawingCodeGenerator()
    
    # 取得統計資訊
    stats = drawing_controller.get_statistics()
    
    # 取得最近的圖檔
    recent_drawings = drawing_controller.get_drawing_list(page=1, per_page=5)
    
    # 取得可用的編碼選項
    code_options = code_generator.get_available_codes()
    
    return render_template('index.html', 
                         stats=stats,
                         recent_drawings=recent_drawings,
                         code_options=code_options)

@bp.route('/dashboard')
@login_required
def dashboard():
    """儀表板頁面"""
    return render_template('dashboard.html')

@bp.route('/api/generate-code', methods=['POST'])
@login_required
def generate_code():
    """API端點：生成圖檔編碼"""
    try:
        data = request.get_json()
        
        code_generator = DrawingCodeGenerator()
        result = code_generator.generate_code(
            customer_code=data.get('customer_code'),
            project_code=data.get('project_code'),
            category_code=data.get('category_code'),
            sequence_number=data.get('sequence_number'),
            version_code=data.get('version_code', 'R01')
        )
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'errors': [f'生成編碼時發生錯誤: {str(e)}']
        }), 500

@bp.route('/api/parse-code', methods=['POST'])
@login_required
def parse_code():
    """API端點：解析圖檔編碼"""
    try:
        data = request.get_json()
        drawing_code = data.get('drawing_code')
        
        if not drawing_code:
            return jsonify({
                'success': False,
                'error': '請提供圖檔編碼'
            }), 400
        
        code_generator = DrawingCodeGenerator()
        result = code_generator.parse_code(drawing_code)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'解析編碼時發生錯誤: {str(e)}'
        }), 500

@bp.route('/api/code-options')
@login_required
def get_code_options():
    """API端點：取得編碼選項"""
    try:
        code_generator = DrawingCodeGenerator()
        options = code_generator.get_available_codes()
        
        return jsonify({
            'success': True,
            'options': options
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'取得編碼選項時發生錯誤: {str(e)}'
        }), 500

@bp.route('/api/next-sequence', methods=['POST'])
@login_required
def get_next_sequence():
    """API端點：取得下一個序號"""
    try:
        data = request.get_json()
        
        code_generator = DrawingCodeGenerator()
        sequence = code_generator.get_next_sequence(
            customer_code=data.get('customer_code'),
            project_code=data.get('project_code'),
            category_code=data.get('category_code')
        )
        
        return jsonify({
            'success': True,
            'sequence': sequence
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'取得序號時發生錯誤: {str(e)}'
        }), 500

@bp.route('/favicon.ico')
def favicon():
    """提供 favicon"""
    return send_from_directory(os.path.join(bp.root_path, '..', 'static', 'images'),
                              'favicon.ico', mimetype='image/vnd.microsoft.icon')

@bp.route('/api/statistics')
@login_required
def get_statistics():
    """API端點：取得統計資訊"""
    try:
        drawing_controller = DrawingController()
        stats = drawing_controller.get_statistics()
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'取得統計資訊時發生錯誤: {str(e)}'
        }), 500