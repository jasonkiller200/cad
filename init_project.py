#!/usr/bin/env python3
"""
AutoCAD圖檔編碼管理系統 - 專案初始化腳本
按照 SDD 規格驅動開發流程初始化專案
"""

import os
import sys
from datetime import datetime

def create_directories():
    """建立必要的目錄結構"""
    directories = [
        'app/forms',
        'app/templates/auth',
        'app/templates/drawings',
        'app/templates/vendors',
        'app/templates/costs',
        'app/static/css',
        'app/static/js',
        'app/static/images',
        'app/static/uploads',
        'app/services',
        'app/utils',
        'app/migrations',
        'storage/drawings',
        'storage/previews',
        'storage/exports',
        'storage/backups',
        'tests',
        'docs',
        'scripts'
    ]
    
    print("📁 建立目錄結構...")
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"   ✓ 建立目錄: {directory}")
        else:
            print(f"   - 目錄已存在: {directory}")

def create_env_file():
    """建立 .env 檔案"""
    if not os.path.exists('.env'):
        print("📝 建立環境設定檔...")
        with open('.env.example', 'r', encoding='utf-8') as f:
            content = f.read()
        
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(content)
        print("   ✓ 已從 .env.example 建立 .env 檔案")
        print("   ⚠️  請編輯 .env 檔案設定您的環境變數")
    else:
        print("   - .env 檔案已存在")

def install_dependencies():
    """安裝依賴套件"""
    print("📦 安裝 Python 依賴套件...")
    try:
        os.system("pip install -r requirements.txt")
        print("   ✓ 依賴套件安裝完成")
    except Exception as e:
        print(f"   ❌ 安裝依賴套件時發生錯誤: {e}")
        return False
    return True

def init_database():
    """初始化資料庫"""
    print("🗄️ 初始化資料庫...")
    try:
        # 初始化 Flask-Migrate
        os.system("flask db init")
        
        # 建立初始遷移
        os.system("flask db migrate -m 'Initial migration'")
        
        # 應用遷移
        os.system("flask db upgrade")
        
        print("   ✓ 資料庫初始化完成")
        return True
    except Exception as e:
        print(f"   ❌ 初始化資料庫時發生錯誤: {e}")
        return False

def create_admin_user():
    """建立管理員使用者"""
    print("👤 建立管理員帳號...")
    try:
        os.system("flask create-admin")
        print("   ✓ 管理員帳號建立完成")
        print("   📧 預設帳號: admin")
        print("   🔑 預設密碼: admin123")
        print("   ⚠️  請登入後立即修改密碼")
        return True
    except Exception as e:
        print(f"   ❌ 建立管理員帳號時發生錯誤: {e}")
        return False

def create_sample_data():
    """建立範例資料"""
    print("📊 建立範例資料...")
    
    sample_script = """
from app import create_app, db
from app.models.vendor import Vendor
from app.models.user import User

app = create_app()

with app.app_context():
    # 建立範例廠商
    vendors_data = [
        {
            'vendor_code': 'HON001',
            'vendor_name': '鴻準精密工業',
            'contact_person': '張經理',
            'phone': '02-1234-5678',
            'email': 'manager@honhai.com',
            'specialties': ['CNC加工', '精密模具', '沖壓加工'],
            'rating': 'A'
        },
        {
            'vendor_code': 'QUA001', 
            'vendor_name': '廣達電腦',
            'contact_person': '李主任',
            'phone': '03-9876-5432',
            'email': 'director@quanta.com',
            'specialties': ['電子組裝', '測試治具'],
            'rating': 'A'
        },
        {
            'vendor_code': 'PEG001',
            'vendor_name': '和碩聯合科技',
            'contact_person': '王工程師',
            'phone': '02-5555-1234',
            'email': 'engineer@pegatron.com',
            'specialties': ['表面處理', '組裝加工'],
            'rating': 'B'
        }
    ]
    
    for vendor_data in vendors_data:
        existing = Vendor.get_by_code(vendor_data['vendor_code'])
        if not existing:
            vendor = Vendor(
                vendor_code=vendor_data['vendor_code'],
                vendor_name=vendor_data['vendor_name'],
                contact_person=vendor_data['contact_person'],
                phone=vendor_data['phone'],
                email=vendor_data['email'],
                rating=vendor_data['rating']
            )
            vendor.set_specialties(vendor_data['specialties'])
            vendor.save()
            print(f"   ✓ 建立廠商: {vendor.vendor_name}")
    
    print("範例資料建立完成！")
"""
    
    try:
        with open('tmp_create_sample_data.py', 'w', encoding='utf-8') as f:
            f.write(sample_script)
        
        os.system("python tmp_create_sample_data.py")
        os.remove('tmp_create_sample_data.py')
        
        print("   ✓ 範例資料建立完成")
        return True
    except Exception as e:
        print(f"   ❌ 建立範例資料時發生錯誤: {e}")
        return False

def print_success_message():
    """顯示成功訊息"""
    print("\n" + "="*60)
    print("🎉 AutoCAD 圖檔編碼管理系統初始化完成！")
    print("="*60)
    print()
    print("📋 系統資訊:")
    print("   • 基於 Flask MVC 架構")
    print("   • 按照 SDD 規格驅動開發")
    print("   • 支援圖檔編碼自動生成")
    print("   • 完整的檔案管理功能")
    print("   • 廠商與成本管理")
    print("   • 權限分級控制")
    print()
    print("🚀 啟動方式:")
    print("   1. 確認 .env 檔案設定正確")
    print("   2. 執行: python run.py")
    print("   3. 開啟瀏覽器: http://localhost:5000")
    print()
    print("🔐 預設管理員帳號:")
    print("   • 帳號: admin")
    print("   • 密碼: admin123")
    print("   • 請登入後立即修改密碼")
    print()
    print("📚 更多資訊:")
    print("   • 查看 README.md 了解詳細使用說明")
    print("   • 查看 AutoCAD_Drawing_Management_System_SDD.md 了解系統設計")
    print("   • 查看 Flask_AutoCAD_Project_Structure.md 了解專案結構")
    print()
    print("="*60)

def main():
    """主要初始化流程"""
    print("🔧 AutoCAD 圖檔編碼管理系統 - 專案初始化")
    print(f"⏰ 開始時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # 檢查 Python 版本
    if sys.version_info < (3, 7):
        print("❌ 需要 Python 3.7 或更新版本")
        sys.exit(1)
    
    try:
        # 執行初始化步驟
        create_directories()
        create_env_file()
        
        if not install_dependencies():
            return
        
        if not init_database():
            return
        
        if not create_admin_user():
            return
        
        create_sample_data()
        
        print_success_message()
        
    except KeyboardInterrupt:
        print("\n❌ 初始化被使用者中斷")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 初始化過程中發生錯誤: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()