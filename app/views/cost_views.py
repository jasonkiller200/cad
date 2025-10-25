"""
成本相關路由
"""

from flask import Blueprint

bp = Blueprint('costs', __name__)

@bp.route('/')
def index():
    """成本列表"""
    return "成本管理頁面 - 開發中"

@bp.route('/reports')
def reports():
    """成本報表"""
    return "成本報表頁面 - 開發中"