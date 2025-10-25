# AutoCAD 圖檔編碼管理系統

[![Python Version](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![Flask Version](https://img.shields.io/badge/flask-2.3+-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

一個基於 Flask MVC 架構的專業圖檔編碼管理系統，按照 SDD（系統設計文件）規格驅動開發。

## 🎯 系統特色

### 核心功能
- **🔢 標準化編碼生成** - 自動產生符合企業標準的圖檔編碼
- **📁 完整檔案管理** - 支援 DWG/DXF 檔案上傳、下載、預覽
- **🏭 廠商資訊管理** - 加工廠商資料維護與專長分類
- **💰 成本追蹤控制** - 報價歷史記錄與成本分析（主管權限）
- **👥 權限分級管理** - 管理員/主管/一般使用者三級權限
- **📊 統計報表功能** - 多維度數據分析與可視化

### 編碼標準
```
格式: [客戶代碼]-[專案代碼]-[零件類別]-[序號]-[版本]
範例: TSM-P2025-ASM-001-R01
說明: 台積電-Project2025-組裝圖-序號001-正式版本01
```

## 🚀 快速開始

### 自動安裝（推薦）
```bash
# 1. 執行自動初始化腳本
python init_project.py

# 2. 啟動系統
python run.py

# 3. 開啟瀏覽器
# 訪問 http://localhost:5000
```

### 預設管理員帳號
- **帳號**: admin
- **密碼**: admin123
- **⚠️ 請登入後立即修改密碼**

## 📋 主要功能

### 1. 圖檔編碼生成
- 按照標準格式自動生成編碼
- 支援客戶、專案、類別分類
- 序號自動遞增避免重複
- 版本控制機制

### 2. 檔案管理
- DWG/DXF 檔案上傳下載
- 自動生成預覽圖
- 檔案版本控制
- 規格與用途說明

### 3. 廠商管理
- 加工廠商基本資料
- 專長分類與評等
- 廠商與圖檔關聯
- 主要/協力/替代廠商分類

### 4. 成本管理（主管權限）
- 報價記錄與歷史
- 實際成本追蹤
- 預算執行監控
- 成本分析報表

## 🏗️ 技術架構

### 後端: Flask MVC
- **Model**: SQLAlchemy ORM
- **View**: Jinja2 模板 + RESTful API
- **Controller**: 業務邏輯層

### 資料庫設計
基於 SDD 規格的完整資料表結構：
- 圖檔主檔表
- 廠商主檔表
- 圖檔廠商關聯表
- 成本記錄表
- 使用者權限表

## 📁 專案結構

```
AutoCAD_Drawing_System/
├── app/                         # Flask 應用程式
│   ├── models/                  # 資料模型 (Model)
│   │   ├── drawing.py          # 圖檔模型
│   │   ├── vendor.py           # 廠商模型
│   │   ├── cost.py             # 成本模型
│   │   └── user.py             # 使用者模型
│   ├── views/                   # 路由控制 (View)
│   │   ├── main.py             # 主要路由
│   │   ├── drawing_views.py    # 圖檔相關路由
│   │   ├── vendor_views.py     # 廠商相關路由
│   │   └── auth_views.py       # 認證相關路由
│   ├── controllers/             # 業務邏輯 (Controller)
│   │   ├── code_generator.py   # 編碼生成器
│   │   ├── drawing_controller.py # 圖檔業務邏輯
│   │   └── file_controller.py  # 檔案處理邏輯
│   ├── templates/               # HTML 模板
│   └── static/                  # 靜態資源
├── storage/                     # 檔案儲存
│   ├── drawings/               # 圖檔存放
│   ├── previews/               # 預覽圖
│   └── backups/                # 備份檔案
├── config.py                    # 配置設定
├── run.py                       # 應用程式入口
└── init_project.py             # 初始化腳本
```

## 🔧 開發指南

### SDD 規格驅動開發
本專案嚴格按照 `AutoCAD_Drawing_Management_System_SDD.md` 系統設計文件進行開發：

1. **Model 層**: 按照 SDD 第3章資料庫設計實作
2. **Controller 層**: 按照 SDD 第4章功能模組設計實作  
3. **View 層**: 按照 SDD 第5章使用者介面設計實作
4. **測試**: 按照 SDD 第9章測試計畫執行

### 新增功能流程
1. 在 SDD 文件中定義規格
2. 實作 Model → Controller → View
3. 撰寫測試案例
4. 更新文件

## 📚 相關文件

- **📋 系統設計文件**: `AutoCAD_Drawing_Management_System_SDD.md`
- **🏗️ 專案結構說明**: `Flask_AutoCAD_Project_Structure.md`
- **📝 原始需求文件**: `tmp_rovodev_drawing_coding_system.md`

## 🧪 測試與部署

### 執行測試
```bash
python -m pytest
```

### 生產部署
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

## 📝 更新日誌

### v1.0.0 (2025-01-15)
- ✅ 完整 MVC 架構實作
- ✅ 按照 SDD 規格開發
- ✅ 圖檔編碼生成系統
- ✅ 檔案管理功能
- ✅ 廠商與成本管理
- ✅ 權限控制機制

---

**開發方式**: SDD 規格驅動開發  
**架構**: Flask MVC  
**開發者**: Rovo Dev  
**版本**: 1.0.0