"""
廠商相關路由
"""

from flask import Blueprint

bp = Blueprint('vendors', __name__)

@bp.route('/')
def index():
    """廠商列表"""
    return "廠商管理頁面 - 開發中"

@bp.route('/create')
def create():
    """建立廠商"""
    return "建立廠商頁面 - 開發中"