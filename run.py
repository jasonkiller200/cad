import os
from app import create_app, db
from app.models.user import User
from app.models.drawing import Drawing
from app.models.vendor import Vendor
from app.models.cost import Cost

# 取得配置環境
config_name = os.environ.get('FLASK_ENV') or 'development'
app = create_app(config_name)

@app.shell_context_processor
def make_shell_context():
    """為 Flask shell 提供上下文"""
    return {
        'db': db, 
        'User': User, 
        'Drawing': Drawing, 
        'Vendor': Vendor, 
        'Cost': Cost
    }

@app.cli.command()
def init_db():
    """初始化資料庫"""
    db.create_all()
    print('資料庫初始化完成！')

@app.cli.command()
def create_admin():
    """建立管理員帳號"""
    from werkzeug.security import generate_password_hash
    
    admin = User(
        username='admin',
        email='admin@autocad-system.com',
        full_name='系統管理員',
        role='admin',
        password_hash=generate_password_hash('admin123')
    )
    
    db.session.add(admin)
    db.session.commit()
    print('管理員帳號建立完成！')
    print('帳號: admin')
    print('密碼: admin123')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)