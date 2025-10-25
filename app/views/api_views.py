"""
API 相關路由
"""

from flask import Blueprint, jsonify

bp = Blueprint('api', __name__)

@bp.route('/')
def index():
    """API首頁"""
    return jsonify({
        'message': 'AutoCAD圖檔編碼管理系統 API',
        'version': '1.0.0',
        'status': 'ok'
    })

@bp.route('/health')
def health():
    """健康檢查"""
    return jsonify({'status': 'healthy'})