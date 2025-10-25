from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from flask_cors import CORS
from flask_mail import Mail
from config import config

# 初始化擴展
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
csrf = CSRFProtect()
cors = CORS()
mail = Mail()

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # 初始化擴展
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    cors.init_app(app)
    mail.init_app(app)
    
    # 配置 login_manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '請先登入以存取此頁面。'
    login_manager.login_message_category = 'info'
    
    # 使用者載入回調
    from app.models.user import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # 註冊藍圖
    from app.views.main import bp as main_bp
    app.register_blueprint(main_bp)
    
    from app.views.auth_views import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from app.views.drawing_views import bp as drawing_bp
    app.register_blueprint(drawing_bp, url_prefix='/drawings')
    
    from app.views.vendor_views import bp as vendor_bp
    app.register_blueprint(vendor_bp, url_prefix='/vendors')
    
    from app.views.cost_views import bp as cost_bp
    app.register_blueprint(cost_bp, url_prefix='/costs')
    
    from app.views.api_views import bp as api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # 建立儲存目錄
    import os
    storage_dirs = ['drawings', 'previews', 'exports', 'backups']
    for dir_name in storage_dirs:
        dir_path = os.path.join(app.config['UPLOAD_FOLDER'], dir_name)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
    
    return app

# 避免循環導入，在最後導入模型
from app.models import user, drawing, vendor, cost