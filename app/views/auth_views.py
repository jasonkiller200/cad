"""
認證相關路由 - 登入、登出、註冊
"""

from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
from app.models.user import User
from app import db

bp = Blueprint('auth', __name__)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """使用者登入"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        if request.is_json:
            # API 請求
            data = request.get_json()
            username = data.get('username')
            password = data.get('password')
        else:
            # 表單請求
            username = request.form.get('username')
            password = request.form.get('password')
            
        # 調試輸出
        print(f"[DEBUG] 登入嘗試 - 使用者: {username}, 密碼長度: {len(password) if password else 0}")
        print(f"[DEBUG] 請求方式: {request.method}, Content-Type: {request.content_type}")
        
        if not username or not password:
            error_msg = '請輸入使用者名稱和密碼'
            if request.is_json:
                return jsonify({'success': False, 'error': error_msg}), 400
            flash(error_msg, 'error')
            return render_template('auth/login.html')
        
        # 驗證使用者
        user = User.get_by_username(username)
        if user and user.check_password(password):
            login_user(user, remember=True)
            user.update_last_login()
            
            if request.is_json:
                return jsonify({
                    'success': True,
                    'message': '登入成功',
                    'user': user.to_dict()
                })
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('main.index'))
        else:
            error_msg = '使用者名稱或密碼錯誤'
            if request.is_json:
                return jsonify({'success': False, 'error': error_msg}), 401
            flash(error_msg, 'error')
    
    return render_template('auth/login.html')

@bp.route('/logout')
@login_required
def logout():
    """使用者登出"""
    logout_user()
    flash('您已成功登出', 'info')
    return redirect(url_for('auth.login'))

@bp.route('/register', methods=['GET', 'POST'])
def register():
    """使用者註冊"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        if request.is_json:
            # API 請求
            data = request.get_json()
        else:
            # 表單請求
            data = request.form.to_dict()
        
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        confirm_password = data.get('confirm_password')
        full_name = data.get('full_name')
        
        # 驗證輸入
        errors = []
        
        if not username:
            errors.append('請輸入使用者名稱')
        elif len(username) < 3:
            errors.append('使用者名稱至少需要3個字元')
        elif User.get_by_username(username):
            errors.append('使用者名稱已存在')
        
        if not email:
            errors.append('請輸入電子郵件')
        elif User.get_by_email(email):
            errors.append('電子郵件已被使用')
        
        if not password:
            errors.append('請輸入密碼')
        elif len(password) < 6:
            errors.append('密碼至少需要6個字元')
        
        if password != confirm_password:
            errors.append('密碼確認不一致')
        
        if errors:
            if request.is_json:
                return jsonify({'success': False, 'errors': errors}), 400
            for error in errors:
                flash(error, 'error')
            return render_template('auth/register.html')
        
        try:
            # 建立新使用者
            user = User.create_user(
                username=username,
                email=email,
                password=password,
                full_name=full_name,
                role='user'
            )
            
            if request.is_json:
                return jsonify({
                    'success': True,
                    'message': '註冊成功',
                    'user': user.to_dict()
                })
            
            flash('註冊成功，請登入', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            error_msg = f'註冊失敗: {str(e)}'
            if request.is_json:
                return jsonify({'success': False, 'error': error_msg}), 500
            flash(error_msg, 'error')
    
    return render_template('auth/register.html')

@bp.route('/profile')
@login_required
def profile():
    """使用者個人資料"""
    return render_template('auth/profile.html', user=current_user)

@bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    """修改密碼"""
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    current_password = data.get('current_password')
    new_password = data.get('new_password')
    confirm_password = data.get('confirm_password')
    
    # 驗證輸入
    errors = []
    
    if not current_password:
        errors.append('請輸入目前密碼')
    elif not current_user.check_password(current_password):
        errors.append('目前密碼錯誤')
    
    if not new_password:
        errors.append('請輸入新密碼')
    elif len(new_password) < 6:
        errors.append('新密碼至少需要6個字元')
    
    if new_password != confirm_password:
        errors.append('新密碼確認不一致')
    
    if errors:
        if request.is_json:
            return jsonify({'success': False, 'errors': errors}), 400
        for error in errors:
            flash(error, 'error')
        return redirect(url_for('auth.profile'))
    
    try:
        # 更新密碼
        current_user.set_password(new_password)
        db.session.commit()
        
        if request.is_json:
            return jsonify({'success': True, 'message': '密碼修改成功'})
        
        flash('密碼修改成功', 'success')
        return redirect(url_for('auth.profile'))
        
    except Exception as e:
        db.session.rollback()
        error_msg = f'修改密碼失敗: {str(e)}'
        if request.is_json:
            return jsonify({'success': False, 'error': error_msg}), 500
        flash(error_msg, 'error')
        return redirect(url_for('auth.profile'))

@bp.route('/api/user-info')
@login_required
def get_user_info():
    """API端點：取得使用者資訊"""
    return jsonify({
        'success': True,
        'user': current_user.to_dict()
    })