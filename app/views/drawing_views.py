"""
圖檔相關路由 - 圖檔的 CRUD 操作
"""

from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify, send_file, abort, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.controllers.drawing_controller import DrawingController
from app.controllers.code_generator import DrawingCodeGenerator
from app.models.drawing import Drawing
import os

bp = Blueprint('drawings', __name__)

@bp.route('/')
@login_required
def index():
    """圖檔列表頁面"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # 取得篩選條件
    filters = {
        'keyword': request.args.get('keyword'),
        'customer_code': request.args.get('customer_code'),
        'project_code': request.args.get('project_code'),
        'category_code': request.args.get('category_code'),
        'created_by': request.args.get('created_by')
    }
    
    # 移除空值
    filters = {k: v for k, v in filters.items() if v}
    
    drawing_controller = DrawingController()
    result = drawing_controller.get_drawing_list(page, per_page, filters)
    
    # 取得編碼選項供篩選使用
    code_generator = DrawingCodeGenerator()
    code_options = code_generator.get_available_codes()
    
    return render_template('drawings/list.html', 
                         drawings=result['drawings'],
                         pagination=result,
                         filters=filters,
                         code_options=code_options)

@bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """建立新圖檔"""
    if request.method == 'POST':
        drawing_controller = DrawingController()
        
        # 取得表單資料
        data = {
            'customer_code': request.form.get('customer_code'),
            'project_code': request.form.get('project_code'),
            'category_code': request.form.get('category_code'),
            'sequence_number': request.form.get('sequence_number', type=int),
            'version_code': request.form.get('version_code', 'R01'),
            'drawing_name': request.form.get('drawing_name'),
            'specifications': request.form.get('specifications'),
            'usage_description': request.form.get('usage_description')
        }
        
        # 取得上傳的檔案
        file = request.files.get('drawing_file')
        
        # 建立圖檔
        result = drawing_controller.create_drawing(
            data=data,
            file=file if file and file.filename else None,
            created_by=current_user.username
        )
        
        if result['success']:
            flash('圖檔建立成功', 'success')
            return redirect(url_for('drawings.detail', drawing_code=result['drawing'].drawing_code))
        else:
            for error in result['errors']:
                flash(error, 'error')
    
    # 取得編碼選項
    code_generator = DrawingCodeGenerator()
    code_options = code_generator.get_available_codes()
    
    return render_template('drawings/create.html', code_options=code_options)

@bp.route('/<drawing_code>')
@login_required
def detail(drawing_code):
    """圖檔詳細資訊"""
    drawing_controller = DrawingController()
    result = drawing_controller.get_drawing_detail(drawing_code)
    
    if not result['success']:
        flash(result['error'], 'error')
        return redirect(url_for('drawings.index'))
    
    drawing = result['drawing']
    vendors = result['vendors']
    costs = result['costs']
    
    # 檢查權限（成本資訊只有主管能看）
    can_view_costs = current_user.can_view_costs()
    
    return render_template('drawings/detail.html',
                         drawing=drawing,
                         vendors=vendors,
                         costs=costs if can_view_costs else None,
                         can_view_costs=can_view_costs)

@bp.route('/<drawing_code>/edit', methods=['GET', 'POST'])
@login_required
def edit(drawing_code):
    """編輯圖檔"""
    drawing = Drawing.get_by_code(drawing_code)
    if not drawing:
        flash('圖檔不存在', 'error')
        return redirect(url_for('drawings.index'))
    
    if request.method == 'POST':
        drawing_controller = DrawingController()
        
        # 取得更新資料
        data = {
            'drawing_name': request.form.get('drawing_name'),
            'specifications': request.form.get('specifications'),
            'usage_description': request.form.get('usage_description')
        }
        
        # 取得上傳的檔案
        file = request.files.get('drawing_file')
        
        # 更新圖檔
        result = drawing_controller.update_drawing(
            drawing_code=drawing_code,
            data=data,
            file=file if file and file.filename else None
        )
        
        if result['success']:
            flash('圖檔更新成功', 'success')
            return redirect(url_for('drawings.detail', drawing_code=drawing_code))
        else:
            for error in result['errors']:
                flash(error, 'error')
    
    return render_template('drawings/edit.html', drawing=drawing)

@bp.route('/<drawing_code>/delete', methods=['POST'])
@login_required
def delete(drawing_code):
    """刪除圖檔"""
    if not current_user.is_admin():
        flash('您沒有權限執行此操作', 'error')
        return redirect(url_for('drawings.detail', drawing_code=drawing_code))
    
    drawing_controller = DrawingController()
    result = drawing_controller.delete_drawing(drawing_code)
    
    if result['success']:
        flash('圖檔刪除成功', 'success')
        return redirect(url_for('drawings.index'))
    else:
        for error in result['errors']:
            flash(error, 'error')
        return redirect(url_for('drawings.detail', drawing_code=drawing_code))

@bp.route('/<drawing_code>/download')
@login_required
def download(drawing_code):
    """下載圖檔"""
    drawing = Drawing.get_by_code(drawing_code)
    if not drawing:
        abort(404)
    
    if not drawing.file_path or not os.path.exists(drawing.file_path):
        flash('檔案不存在', 'error')
        return redirect(url_for('drawings.detail', drawing_code=drawing_code))
    
    return send_file(
        drawing.file_path,
        as_attachment=True,
        download_name=drawing.full_filename
    )

@bp.route('/<drawing_code>/preview')
@login_required
def preview(drawing_code):
    """預覽圖檔"""
    drawing = Drawing.get_by_code(drawing_code)
    if not drawing:
        abort(404)
    
    # 構建預覽圖的絕對檔案系統路徑
    absolute_preview_path = os.path.join(current_app.static_folder, drawing.preview_image_path)

    if not os.path.exists(absolute_preview_path):
        # 如果檔案不存在，返回預設預覽圖
        default_preview_path = os.path.join(current_app.static_folder, 'images', 'no-preview.png')
        if os.path.exists(default_preview_path):
            return send_file(default_preview_path)
        abort(404)
    
    return send_file(absolute_preview_path)

# API 端點
@bp.route('/api/list')
@login_required
def api_list():
    """API端點：取得圖檔列表"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # 取得篩選條件
        filters = {
            'keyword': request.args.get('keyword'),
            'customer_code': request.args.get('customer_code'),
            'project_code': request.args.get('project_code'),
            'category_code': request.args.get('category_code'),
            'created_by': request.args.get('created_by')
        }
        
        # 移除空值
        filters = {k: v for k, v in filters.items() if v}
        
        drawing_controller = DrawingController()
        result = drawing_controller.get_drawing_list(page, per_page, filters)
        
        # 轉換為 JSON 格式
        drawings_data = [drawing.to_dict() for drawing in result['drawings']]
        
        return jsonify({
            'success': True,
            'drawings': drawings_data,
            'pagination': {
                'total': result['total'],
                'pages': result['pages'],
                'current_page': result['current_page'],
                'per_page': result['per_page'],
                'has_prev': result['has_prev'],
                'has_next': result['has_next'],
                'prev_num': result['prev_num'],
                'next_num': result['next_num']
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'取得圖檔列表時發生錯誤: {str(e)}'
        }), 500

@bp.route('/api/<drawing_code>')
@login_required
def api_detail(drawing_code):
    """API端點：取得圖檔詳細資訊"""
    try:
        drawing_controller = DrawingController()
        result = drawing_controller.get_drawing_detail(drawing_code)
        
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 404
        
        # 檢查權限
        can_view_costs = current_user.can_view_costs()
        
        response_data = {
            'success': True,
            'drawing': result['drawing'].to_dict(include_relations=True),
            'vendors': {
                'primary': result['vendors']['primary'].to_dict() if result['vendors']['primary'] else None,
                'secondary': [v.to_dict() for v in result['vendors']['secondary']],
                'alternative': [v.to_dict() for v in result['vendors']['alternative']]
            }
        }
        
        if can_view_costs:
            response_data['costs'] = {
                'latest': result['costs']['latest'].to_dict() if result['costs']['latest'] else None,
                'history': [c.to_dict() for c in result['costs']['history']]
            }
        
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'取得圖檔詳細資訊時發生錯誤: {str(e)}'
        }), 500