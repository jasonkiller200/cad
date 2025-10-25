import os
from datetime import timedelta

class Config:
    # 基礎配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'autocad-drawing-system-secret-key-2025'
    
    # 資料庫配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.dirname(__file__), 'autocad_system.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 檔案上傳配置
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'storage')
    PREVIEW_FOLDER = os.path.join(os.path.dirname(__file__), 'app', 'static', 'previews')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS = {'dwg', 'dxf', 'pdf', 'png', 'jpg', 'jpeg'}
    
    # JWT 配置
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-for-autocad-system'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

    # 外部工具路徑配置
    # ODA File Converter 用於 DWG <-> DXF 轉換
    ODA_FILE_CONVERTER_PATH = os.environ.get('ODA_CONVERTER_PATH') or r"C:\Program Files\ODA\ODAFileConverter 26.9.0\ODAFileConverter.exe"
    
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
    
    # 圖檔編碼配置
    CUSTOMER_CODES = {
        'TSM': '台積電',
        'MTK': '聯發科',
        'FOX': '鴻海科技',
        'QUA': '廣達電腦',
        'PEG': '和碩聯合',
        'INT': '內部專案',
        'TST': '測試專案'
    }
    
    PROJECT_CODES = {
        'P2025': 'Project 2025',
        'M2024': 'Maintenance 2024',
        'D2025': 'Development 2025',
        'R2024': 'Research 2024'
    }
    
    CATEGORY_CODES = {
        'ASM': '組裝圖',
        'PRT': '零件圖',
        'JIG': '治具圖',
        'MLD': '模具圖',
    }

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
