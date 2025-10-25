# Flask AutoCAD 圖檔編碼管理系統 - 專案結構

## 專案目錄結構

```
AutoCAD_Drawing_System/
├── app/                         # Flask 應用程式主目錄
│   ├── __init__.py             # Flask App 初始化
│   ├── config.py               # 配置文件
│   │
│   ├── models/                 # Model 層 (資料模型)
│   │   ├── __init__.py
│   │   ├── drawing.py          # 圖檔資料模型
│   │   ├── vendor.py           # 廠商資料模型
│   │   ├── cost.py             # 成本資料模型
│   │   ├── user.py             # 使用者資料模型
│   │   └── base.py             # 基礎模型類別
│   │
│   ├── views/                  # View 層 (路由控制)
│   │   ├── __init__.py
│   │   ├── main.py             # 主要路由
│   │   ├── drawing_views.py    # 圖檔相關路由
│   │   ├── vendor_views.py     # 廠商相關路由
│   │   ├── cost_views.py       # 成本相關路由
│   │   ├── auth_views.py       # 認證相關路由
│   │   └── api_views.py        # API 路由
│   │
│   ├── controllers/            # Controller 層 (業務邏輯)
│   │   ├── __init__.py
│   │   ├── drawing_controller.py    # 圖檔業務邏輯
│   │   ├── vendor_controller.py     # 廠商業務邏輯
│   │   ├── cost_controller.py       # 成本業務邏輯
│   │   ├── file_controller.py       # 檔案處理邏輯
│   │   ├── code_generator.py        # 編碼生成邏輯
│   │   └── auth_controller.py       # 認證業務邏輯
│   │
│   ├── forms/                  # WTF 表單定義
│   │   ├── __init__.py
│   │   ├── drawing_forms.py    # 圖檔表單
│   │   ├── vendor_forms.py     # 廠商表單
│   │   ├── cost_forms.py       # 成本表單
│   │   └── auth_forms.py       # 認證表單
│   │
│   ├── templates/              # Jinja2 模板
│   │   ├── base.html           # 基礎模板
│   │   ├── index.html          # 首頁
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   ├── drawings/
│   │   │   ├── list.html
│   │   │   ├── detail.html
│   │   │   ├── create.html
│   │   │   └── edit.html
│   │   ├── vendors/
│   │   │   ├── list.html
│   │   │   ├── detail.html
│   │   │   └── create.html
│   │   └── costs/
│   │       ├── list.html
│   │       ├── detail.html
│   │       └── reports.html
│   │
│   ├── static/                 # 靜態資源
│   │   ├── css/
│   │   │   ├── bootstrap.min.css
│   │   │   ├── main.css
│   │   │   └── components.css
│   │   ├── js/
│   │   │   ├── main.js
│   │   │   ├── drawing-manager.js
│   │   │   ├── vendor-manager.js
│   │   │   └── cost-manager.js
│   │   ├── images/
│   │   └── uploads/            # 上傳檔案暫存
│   │
│   ├── services/               # 服務層
│   │   ├── __init__.py
│   │   ├── file_service.py     # 檔案處理服務
│   │   ├── email_service.py    # 郵件服務
│   │   ├── report_service.py   # 報表服務
│   │   └── backup_service.py   # 備份服務
│   │
│   ├── utils/                  # 工具函數
│   │   ├── __init__.py
│   │   ├── decorators.py       # 裝飾器
│   │   ├── validators.py       # 驗證器
│   │   ├── helpers.py          # 輔助函數
│   │   └── exceptions.py       # 例外處理
│   │
│   └── migrations/             # 資料庫遷移
│       ├── versions/
│       ├── alembic.ini
│       └── env.py
│
├── storage/                    # 檔案儲存區
│   ├── drawings/              # 圖檔存放
│   ├── previews/              # 預覽圖存放
│   ├── exports/               # 匯出檔案
│   └── backups/               # 備份檔案
│
├── tests/                     # 測試檔案
│   ├── __init__.py
│   ├── conftest.py            # pytest 配置
│   ├── test_models.py         # 模型測試
│   ├── test_controllers.py    # 控制器測試
│   ├── test_views.py          # 視圖測試
│   ├── test_services.py       # 服務測試
│   └── fixtures/              # 測試資料
│
├── docs/                      # 文件資料
│   ├── api.md                 # API 文件
│   ├── deployment.md          # 部署文件
│   └── user_guide.md          # 使用者手冊
│
├── requirements/              # 依賴套件
│   ├── base.txt              # 基礎依賴
│   ├── dev.txt               # 開發依賴
│   └── prod.txt              # 生產依賴
│
├── scripts/                   # 腳本檔案
│   ├── deploy.sh             # 部署腳本
│   ├── backup.sh             # 備份腳本
│   └── init_db.py            # 資料庫初始化
│
├── .env.example              # 環境變數範例
├── .gitignore               # Git 忽略檔案
├── .flaskenv                # Flask 環境變數
├── config.py                # 主配置檔案
├── requirements.txt         # 依賴套件清單
├── run.py                   # 應用程式入口點
└── README.md               # 專案說明
```

## Flask 應用程式配置

### app/__init__.py
```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from flask_cors import CORS
from config import Config

# 初始化擴展
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
csrf = CSRFProtect()
cors = CORS()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # 初始化擴展
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    cors.init_app(app)
    
    # 配置 login_manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '請先登入以存取此頁面。'
    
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
    
    return app
```

### config.py
```python
import os
from datetime import timedelta

class Config:
    # 基礎配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    
    # 資料庫配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.dirname(__file__), 'autocad_system.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 檔案上傳配置
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'storage')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS = {'dwg', 'dxf', 'pdf', 'png', 'jpg', 'jpeg'}
    
    # JWT 配置
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-string'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # 郵件配置
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    
    # 分頁配置
    POSTS_PER_PAGE = 20
    
    # 語言配置
    LANGUAGES = ['zh', 'en']

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DEV_DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.dirname(__file__), 'autocad_dev.db')

class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql://user:password@localhost/autocad_system'

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
```

### run.py
```python
from app import create_app, db
from app.models import User, Drawing, Vendor, Cost

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db, 
        'User': User, 
        'Drawing': Drawing, 
        'Vendor': Vendor, 
        'Cost': Cost
    }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
```

## 依賴套件清單

### requirements/base.txt
```
Flask==2.3.2
Flask-SQLAlchemy==3.0.5
Flask-Login==0.6.2
Flask-Migrate==4.0.4
Flask-WTF==1.1.1
Flask-JWT-Extended==4.5.2
Flask-CORS==4.0.0
Flask-Mail==0.9.1
WTForms==3.0.1
SQLAlchemy==2.0.19
Werkzeug==2.3.6
Pillow==10.0.0
python-dotenv==1.0.0
PyMySQL==1.1.0
cryptography==41.0.2
```

### requirements/dev.txt
```
-r base.txt
pytest==7.4.0
pytest-flask==1.2.0
pytest-cov==4.1.0
flake8==6.0.0
black==23.7.0
isort==5.12.0
```

## MVC 開發流程

### 第一步：建立 Models
1. 根據 SDD 第3章資料庫設計建立模型
2. 定義資料關聯和驗證規則
3. 建立資料庫遷移檔案

### 第二步：實作 Controllers  
1. 圖檔編碼生成邏輯
2. 檔案上傳處理邏輯
3. 業務邏輯驗證

### 第三步：建立 Views
1. API 端點設計
2. 頁面路由定義
3. 權限控制裝飾器

### 第四步：Templates
1. 基礎模板設計
2. 響應式頁面實作
3. JavaScript 互動功能
```