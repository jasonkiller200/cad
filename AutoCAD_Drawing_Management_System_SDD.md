# AutoCAD 圖檔編碼管理系統 - 系統設計文件 (SDD)

## 文件資訊
- **專案名稱**: AutoCAD 圖檔編碼管理系統
- **文件版本**: 1.0
- **建立日期**: 2025-01-15
- **最後更新**: 2025-01-15
- **作者**: Rovo Dev
- **狀態**: 設計階段

---

## 1. 系統概述

### 1.1 系統目的
建立一個完整的AutoCAD圖檔編碼、管理與成本追蹤系統，提供：
- 標準化圖檔編碼生成
- 圖檔上傳、下載與預覽
- 加工廠商資訊管理
- 成本追蹤與報價歷史
- 權限控制與資料安全

### 1.2 系統範圍
- **使用者**: 工程師、設計師、主管
- **檔案類型**: DWG、DXF格式圖檔
- **廠商管理**: 限定加工廠商
- **成本管理**: 總成本與報價歷史
- **權限控制**: 分層權限管理

### 1.3 編碼標準
```
格式: [客戶代碼]-[專案代碼]-[零件類別]-[序號]-[版本]
範例: TSM-P2025-ASM-001-R01
說明: 台積電-Project2025-組裝圖-序號001-正式版本01
```

---

## 2. 系統架構

### 2.1 技術架構
```
前端層 (Frontend)
├── HTML5 + CSS3 + JavaScript
├── 響應式設計 (RWD)
├── 檔案上傳/下載功能
└── 圖檔預覽功能

後端層 (Backend)
├── Node.js + Express.js
├── RESTful API
├── 檔案處理與儲存
└── 權限驗證機制

資料層 (Database)
├── SQLite (開發環境)
├── MySQL/PostgreSQL (正式環境)
├── 檔案系統儲存
└── 資料備份機制
```

### 2.2 系統模組
```
圖檔編碼模組 (Drawing Code Module)
├── 編碼生成器
├── 編碼驗證器
├── 重複檢查機制
└── 歷史記錄管理

圖檔管理模組 (File Management Module)
├── 檔案上傳處理
├── 版本控制系統
├── 預覽圖生成
└── 檔案下載服務

廠商管理模組 (Vendor Management Module)
├── 廠商資料維護
├── 加工專長分類
├── 廠商評等系統
└── 聯絡資訊管理

成本管理模組 (Cost Management Module)
├── 報價記錄系統
├── 成本追蹤功能
├── 歷史報價查詢
└── 成本分析報表

權限控制模組 (Access Control Module)
├── 使用者認證
├── 角色權限管理
├── 成本資訊保護
└── 操作日誌記錄
```

---

## 3. 資料庫設計

### 3.1 資料表結構

#### 3.1.1 圖檔主檔表 (drawings)
```sql
CREATE TABLE drawings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    drawing_code VARCHAR(50) UNIQUE NOT NULL,
    drawing_name VARCHAR(200) NOT NULL,
    customer_code VARCHAR(10) NOT NULL,
    project_code VARCHAR(10) NOT NULL,
    category_code VARCHAR(10) NOT NULL,
    sequence_number INTEGER NOT NULL,
    version_code VARCHAR(10) NOT NULL,
    specifications TEXT,              -- 規格說明
    usage_description TEXT,           -- 用途說明
    file_path VARCHAR(500),
    preview_image_path VARCHAR(500),
    file_size INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(50),
    status VARCHAR(20) DEFAULT 'active'
);
```

#### 3.1.2 廠商主檔表 (vendors)
```sql
CREATE TABLE vendors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vendor_code VARCHAR(20) UNIQUE NOT NULL,
    vendor_name VARCHAR(200) NOT NULL,
    contact_person VARCHAR(100),
    phone VARCHAR(50),
    email VARCHAR(100),
    address TEXT,
    specialties TEXT,               -- 加工專長 (JSON格式)
    rating VARCHAR(5) DEFAULT 'C',  -- A/B/C級評等
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active'
);
```

#### 3.1.3 圖檔廠商關聯表 (drawing_vendors)
```sql
CREATE TABLE drawing_vendors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    drawing_code VARCHAR(50) NOT NULL,
    vendor_id INTEGER NOT NULL,
    vendor_role VARCHAR(20) NOT NULL, -- primary/secondary/alternative
    start_date DATE,
    end_date DATE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active',
    FOREIGN KEY (vendor_id) REFERENCES vendors(id)
);
```

#### 3.1.4 成本記錄表 (cost_records)
```sql
CREATE TABLE cost_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    drawing_code VARCHAR(50) NOT NULL,
    vendor_id INTEGER NOT NULL,
    quote_amount DECIMAL(12,2),      -- 報價金額
    actual_cost DECIMAL(12,2),       -- 實際成本
    target_cost DECIMAL(12,2),       -- 目標成本
    quote_date DATE,
    quote_valid_until DATE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(50),
    status VARCHAR(20) DEFAULT 'active',
    FOREIGN KEY (vendor_id) REFERENCES vendors(id)
);
```

#### 3.1.5 使用者權限表 (users)
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    email VARCHAR(100),
    role VARCHAR(20) DEFAULT 'user',  -- admin/manager/user
    permissions TEXT,                 -- JSON格式權限設定
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active'
);
```

### 3.2 資料關聯圖
```
drawings (1) ←→ (N) drawing_vendors (N) ←→ (1) vendors
drawings (1) ←→ (N) cost_records (N) ←→ (1) vendors
users (1) ←→ (N) drawings (created_by)
users (1) ←→ (N) cost_records (created_by)
```

---

## 4. 功能模組設計

### 4.1 圖檔編碼生成器

#### 4.1.1 編碼組成
```javascript
編碼格式: {客戶代碼}-{專案代碼}-{零件類別}-{序號}-{版本}

客戶代碼 (3字元):
- TSM: 台積電
- MTK: 聯發科
- FOX: 鴻海科技
- QUA: 廣達電腦
- PEG: 和碩聯合
- INT: 內部專案

專案代碼 (5字元):
- P2025: Project 2025
- M2024: Maintenance 2024
- D2025: Development 2025
- R2024: Research 2024

零件類別 (3字元):
- ASM: 組裝圖
- PRT: 零件圖
- JIG: 治具圖
- MLD: 模具圖
- SCH: 電路圖
- LAY: 佈局圖
- ENG: 工程圖
- INS: 檢驗圖
- PKG: 包裝圖

序號 (3位數): 001-999 (自動遞增)

版本 (3字元):
- R01-R99: 正式版本
- D01-D99: 草稿版本
- A01-A99: 審核版本
- T01-T99: 測試版本
```

#### 4.1.2 編碼生成邏輯
```javascript
class DrawingCodeGenerator {
    generateCode(customerCode, projectCode, categoryCode, sequence, versionCode) {
        // 1. 驗證輸入參數
        // 2. 格式化序號 (補零至3位)
        // 3. 組合編碼
        // 4. 檢查重複
        // 5. 返回編碼結果
    }
    
    getNextSequence(prefix) {
        // 自動取得下一個可用序號
    }
    
    validateCode(code) {
        // 驗證編碼格式正確性
    }
}
```

### 4.2 圖檔管理系統

#### 4.2.1 檔案上傳流程
```javascript
上傳處理流程:
1. 檔案格式驗證 (.dwg, .dxf)
2. 檔案大小檢查 (最大50MB)
3. 病毒掃描檢查
4. 生成唯一檔名
5. 儲存至指定目錄
6. 生成預覽縮圖
7. 更新資料庫記錄
8. 返回上傳結果
```

#### 4.2.2 版本控制機制
```javascript
版本管理規則:
- 同一編碼前綴的檔案視為同一系列
- 版本號自動遞增 (R01→R02→R03)
- 保留所有歷史版本
- 提供版本比較功能
- 支援版本回溯下載
```

#### 4.2.3 預覽圖生成
```javascript
預覽生成方式:
1. 使用AutoCAD API轉換 (理想方案)
2. 提取DWG內嵌縮圖 (備用方案)
3. 手動上傳預覽圖 (人工方案)
4. 預設佔位符圖片 (最終方案)
```

### 4.3 廠商管理系統

#### 4.3.1 廠商資料結構
```javascript
廠商類別定義:
{
  "machining_types": [
    "CNC加工",
    "車床加工", 
    "銑床加工",
    "磨床加工",
    "沖壓加工",
    "鑄造加工",
    "鍛造加工",
    "焊接加工",
    "表面處理",
    "熱處理"
  ],
  "materials": [
    "碳鋼",
    "不鏽鋼", 
    "鋁合金",
    "銅合金",
    "塑膠",
    "複合材料"
  ],
  "capabilities": [
    "小批量生產",
    "大量生產",
    "原型製作",
    "精密加工",
    "急件處理"
  ]
}
```

#### 4.3.2 廠商評等系統
```javascript
評等標準:
A級廠商:
- 品質穩定度 ≥ 95%
- 交期準確率 ≥ 95%
- 價格競爭力 良好
- 合作年限 ≥ 3年

B級廠商:
- 品質穩定度 ≥ 90%
- 交期準確率 ≥ 90%
- 價格競爭力 普通
- 合作年限 ≥ 1年

C級廠商:
- 新廠商或表現待觀察
- 需要加強監控
```

### 4.4 成本管理系統

#### 4.4.1 報價管理流程
```javascript
報價處理流程:
1. 建立報價需求 (圖檔編碼 + 數量)
2. 選擇詢價廠商 (主要/協力/替代)
3. 發送詢價單
4. 收集廠商報價
5. 比價分析
6. 記錄最終選擇
7. 追蹤實際成本
```

#### 4.4.2 成本分析功能
```javascript
分析項目:
- 報價趨勢分析 (時間序列圖)
- 廠商價格比較 (橫向比較圖)
- 成本預算執行率 (目標vs實際)
- 超支預警機制
- 成本節省追蹤
```

---

## 5. 使用者介面設計

### 5.1 主要頁面架構
```
頁面架構:
├── 🏠 首頁儀表板
│   ├── 快速編碼生成
│   ├── 最近使用圖檔
│   ├── 待辦事項提醒
│   └── 系統統計資訊
│
├── 📋 圖檔管理
│   ├── 圖檔列表 (搜尋/篩選)
│   ├── 圖檔詳細資訊
│   ├── 批次上傳功能
│   └── 版本歷史查看
│
├── 🏭 廠商管理
│   ├── 廠商列表
│   ├── 廠商詳細資料
│   ├── 廠商評等管理
│   └── 加工能力設定
│
├── 💰 成本管理 (主管限定)
│   ├── 報價記錄查詢
│   ├── 成本分析報表
│   ├── 預算執行監控
│   └── 成本趨勢分析
│
└── ⚙️ 系統設定
    ├── 使用者管理
    ├── 權限設定
    ├── 編碼規則設定
    └── 系統參數配置
```

### 5.2 響應式設計規範
```css
斷點設計:
- 桌面版: ≥ 1200px (主要使用環境)
- 平板版: 768px - 1199px
- 手機版: < 768px (查看功能為主)

設計原則:
- 行動優先 (Mobile First)
- 漸進增強 (Progressive Enhancement)
- 觸控友善 (Touch Friendly)
- 高對比度 (易讀性)
```

---

## 6. 安全性設計

### 6.1 身份認證
```javascript
認證機制:
- JWT Token 認證
- Session 管理
- 密碼強度檢查
- 帳號鎖定機制
- 雙因子認證 (選配)
```

### 6.2 權限控制
```javascript
權限分級:
管理員 (Admin):
- 完整系統管理權限
- 使用者帳號管理
- 系統設定修改
- 所有資料查看/修改

主管 (Manager):
- 成本資訊查看權限
- 圖檔資料查看/修改
- 廠商資料查看/修改
- 報表查看權限

一般使用者 (User):
- 圖檔資料查看/建立
- 廠商基本資料查看
- 個人資料修改
- 無成本資訊權限
```

### 6.3 資料安全
```javascript
安全措施:
- 檔案上傳病毒掃描
- SQL Injection 防護
- XSS 攻擊防護
- CSRF Token 驗證
- 檔案存取權限控制
- 資料庫加密儲存
- 操作日誌記錄
- 定期資料備份
```

---

## 7. 系統整合

### 7.1 外部系統介接
```javascript
整合需求:
1. AutoCAD API 整合
   - DWG檔案資訊讀取
   - 縮圖自動生成
   - 圖檔內容驗證

2. ERP系統整合 (未來規劃)
   - 成本資料同步
   - 採購單據關聯
   - 庫存資訊查詢

3. 電子郵件系統
   - 報價通知發送
   - 審核提醒通知
   - 系統異常警告
```

### 7.2 API設計規範
```javascript
RESTful API 設計:
GET    /api/drawings          # 取得圖檔列表
POST   /api/drawings          # 建立新圖檔
GET    /api/drawings/:code    # 取得特定圖檔
PUT    /api/drawings/:code    # 更新圖檔資訊
DELETE /api/drawings/:code    # 刪除圖檔

GET    /api/vendors           # 取得廠商列表
POST   /api/vendors           # 建立新廠商
GET    /api/vendors/:id       # 取得特定廠商
PUT    /api/vendors/:id       # 更新廠商資訊

GET    /api/costs             # 取得成本記錄
POST   /api/costs             # 建立成本記錄
PUT    /api/costs/:id         # 更新成本記錄
```

---

## 8. 開發規劃

### 8.1 開發階段規劃
```
第一階段 (MVP - 最小可行產品) - 4週
├── 基礎架構建立
├── 圖檔編碼生成器
├── 簡易圖檔上傳/下載
├── 基本廠商管理
└── 使用者登入系統

第二階段 (核心功能) - 6週  
├── 完整圖檔管理功能
├── 版本控制系統
├── 廠商詳細資料管理
├── 基礎成本記錄功能
└── 權限控制系統

第三階段 (進階功能) - 4週
├── 圖檔預覽功能
├── 報價歷史管理
├── 成本分析報表
├── 批次處理功能
└── 系統優化調整

第四階段 (整合測試) - 2週
├── 整合測試
├── 效能調優
├── 安全性測試
└── 使用者驗收測試
```

### 8.2 技術選型
```javascript
前端技術棧:
- HTML5 + CSS3 + ES6+
- Bootstrap 5 (UI框架)
- Chart.js (圖表展示)
- Dropzone.js (檔案上傳)
- DataTables (表格功能)

後端技術棧:
- Node.js + Express.js
- Multer (檔案上傳處理)
- bcrypt (密碼加密)
- jsonwebtoken (JWT認證)
- node-cron (定時任務)

資料庫:
- SQLite (開發/測試環境)
- MySQL/PostgreSQL (正式環境)
- Redis (快取系統，選配)

開發工具:
- Git (版本控制)
- Visual Studio Code (開發環境)
- Postman (API測試)
- Jest (單元測試)
```

### 8.3 檔案結構規劃
```
AutoCAD_Drawing_System/
├── frontend/                    # 前端檔案
│   ├── css/
│   │   ├── bootstrap.min.css
│   │   ├── main.css
│   │   └── responsive.css
│   ├── js/
│   │   ├── components/
│   │   │   ├── drawing-manager.js
│   │   │   ├── vendor-manager.js
│   │   │   ├── cost-manager.js
│   │   │   └── auth-manager.js
│   │   ├── utils/
│   │   │   ├── api-client.js
│   │   │   ├── file-handler.js
│   │   │   └── validators.js
│   │   └── main.js
│   ├── images/
│   └── uploads/                 # 上傳檔案暫存
│
├── backend/                     # 後端檔案
│   ├── controllers/
│   │   ├── drawing-controller.js
│   │   ├── vendor-controller.js
│   │   ├── cost-controller.js
│   │   └── auth-controller.js
│   ├── models/
│   │   ├── drawing-model.js
│   │   ├── vendor-model.js
│   │   ├── cost-model.js
│   │   └── user-model.js
│   ├── routes/
│   │   ├── drawings.js
│   │   ├── vendors.js
│   │   ├── costs.js
│   │   └── auth.js
│   ├── middleware/
│   │   ├── auth-middleware.js
│   │   ├── upload-middleware.js
│   │   └── validation-middleware.js
│   ├── database/
│   │   ├── connection.js
│   │   ├── migrations/
│   │   └── seeds/
│   ├── services/
│   │   ├── file-service.js
│   │   ├── email-service.js
│   │   └── report-service.js
│   └── app.js
│
├── storage/                     # 檔案儲存區
│   ├── drawings/               # 圖檔存放
│   ├── previews/               # 預覽圖存放
│   ├── exports/                # 匯出檔案
│   └── backups/                # 備份檔案
│
├── tests/                       # 測試檔案
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── docs/                        # 文件資料
│   ├── api-documentation.md
│   ├── user-manual.md
│   └── deployment-guide.md
│
├── config/                      # 設定檔
│   ├── database.json
│   ├── app-config.json
│   └── environment.json
│
├── package.json
├── package-lock.json
├── .gitignore
├── .env.example
└── README.md
```

---

## 9. 測試計畫

### 9.1 測試策略
```javascript
單元測試 (Unit Testing):
- 編碼生成邏輯測試
- 資料驗證函數測試
- 權限檢查函數測試
- 檔案處理函數測試
覆蓋率目標: ≥ 80%

整合測試 (Integration Testing):
- API端點測試
- 資料庫操作測試
- 檔案上傳流程測試
- 權限整合測試

端對端測試 (E2E Testing):
- 完整業務流程測試
- 使用者操作情境測試
- 跨瀏覽器相容性測試

效能測試 (Performance Testing):
- 大檔案上傳測試
- 併發使用者測試
- 資料庫查詢效能測試
- 系統負載測試

安全性測試 (Security Testing):
- 檔案上傳安全測試
- SQL注入攻擊測試
- XSS攻擊防護測試
- 權限繞過測試
```

### 9.2 測試資料準備
```javascript
測試資料集:
1. 使用者測試資料
   - 管理員帳號 x 2
   - 主管帳號 x 3
   - 一般使用者 x 10

2. 圖檔測試資料
   - 各類型圖檔 x 50個
   - 不同版本圖檔 x 20組
   - 大小檔案混合測試

3. 廠商測試資料
   - A級廠商 x 5家
   - B級廠商 x 10家
   - C級廠商 x 15家

4. 成本測試資料
   - 歷史報價記錄 x 100筆
   - 成本變化趨勢資料
   - 異常成本案例
```

---

## 10. 部署規劃

### 10.1 系統需求
```
硬體需求:
最低配置:
- CPU: 2核心 2.0GHz
- 記憶體: 4GB RAM
- 硬碟: 100GB 可用空間
- 網路: 100Mbps

建議配置:
- CPU: 4核心 3.0GHz
- 記憶體: 8GB RAM
- 硬碟: 500GB SSD
- 網路: 1Gbps

軟體需求:
- 作業系統: Windows Server 2019+ / Ubuntu 20.04+
- Node.js: v16.0+
- 資料庫: MySQL 8.0+ / PostgreSQL 13+
- Web伺服器: Nginx 1.20+ (可選)
```

### 10.2 部署架構
```
生產環境架構:
├── Load Balancer (Nginx)
├── Web Application Server (Node.js) x 2
├── Database Server (MySQL/PostgreSQL)
├── File Storage Server (NFS/Cloud Storage)
└── Backup Server

開發環境架構:
├── Development Server
├── Local Database (SQLite)
└── Local File Storage
```

### 10.3 備份策略
```javascript
備份計畫:
資料庫備份:
- 每日自動備份 (完整備份)
- 每小時事務日誌備份
- 保留30天備份資料
- 異地備份存儲

檔案備份:
- 每日增量備份
- 每週完整備份  
- 雲端存儲同步
- 版本控制保護

系統備份:
- 系統設定檔備份
- 應用程式碼備份
- 資料庫結構備份
- 部署腳本備份
```

---

## 11. 維護計畫

### 11.1 監控機制
```javascript
系統監控項目:
效能監控:
- CPU使用率 (警告>70%, 嚴重>90%)
- 記憶體使用率 (警告>80%, 嚴重>95%)
- 硬碟空間 (警告>80%, 嚴重>95%)
- 網路流量監控

應用監控:
- API回應時間 (警告>3秒, 嚴重>10秒)
- 錯誤率統計 (警告>5%, 嚴重>10%)
- 併發使用者數量
- 檔案上傳成功率

業務監控:
- 圖檔編碼生成量
- 檔案上傳下載統計
- 使用者活躍度
- 系統功能使用率
```

### 11.2 維護排程
```
定期維護作業:
每日:
- 備份檢查確認
- 系統日誌檢視
- 效能指標監控
- 安全事件檢查

每週:
- 系統更新檢查
- 硬碟空間清理
- 效能趨勢分析
- 使用者回饋處理

每月:
- 系統安全性掃描
- 資料庫效能調優
- 功能使用統計分析
- 系統容量規劃評估

每季:
- 系統架構檢討
- 災難復原演練
- 安全性滲透測試
- 使用者滿意度調查
```

---

## 12. 風險評估

### 12.1 技術風險
```
高風險項目:
1. DWG檔案預覽功能實作困難
   影響: 使用者體驗下降
   對策: 提供替代預覽方案

2. 大檔案上傳效能問題
   影響: 系統回應緩慢
   對策: 分片上傳、進度顯示

3. 資料庫效能瓶頸
   影響: 查詢速度下降
   對策: 索引優化、快取機制

中風險項目:
1. 瀏覽器相容性問題
   對策: 跨瀏覽器測試

2. 檔案儲存空間不足
   對策: 自動清理、雲端擴充

3. 第三方套件安全漏洞
   對策: 定期更新、安全掃描
```

### 12.2 業務風險
```
營運風險:
1. 使用者接受度不高
   對策: 使用者培訓、介面優化

2. 資料遷移風險
   對策: 完整測試、備份計畫

3. 系統停機風險
   對策: 高可用性架構、災難復原

合規風險:
1. 資料隱私保護
   對策: 權限控制、資料加密

2. 檔案版權問題
   對策: 使用權限控制、浮水印

3. 成本資訊洩露
   對策: 嚴格權限管控
```

---

## 13. 成功指標

### 13.1 技術指標
```
系統效能指標:
- 系統可用性 ≥ 99.5%
- API回應時間 ≤ 2秒
- 檔案上傳成功率 ≥ 99%
- 同時線上使用者 ≥ 50人
- 資料備份成功率 = 100%

品質指標:
- 程式碼覆蓋率 ≥ 80%
- 安全漏洞數量 = 0 (高危險等級)
- 使用者報告錯誤 ≤ 5個/月
- 系統更新成功率 ≥ 95%
```

### 13.2 業務指標
```
使用率指標:
- 使用者採用率 ≥ 80%
- 圖檔編碼使用率 ≥ 90%
- 檔案上傳頻率 ≥ 100個/天
- 成本記錄完整度 ≥ 85%

效益指標:
- 編碼生成時間節省 ≥ 70%
- 圖檔查找時間縮短 ≥ 60%
- 重複編碼錯誤減少 ≥ 90%
- 成本追蹤準確度 ≥ 95%
```

---

## 14. 結論

本系統設計文件詳細規劃了AutoCAD圖檔編碼管理系統的完整架構與實作方案。系統將提供標準化的圖檔編碼生成、完整的檔案管理功能、廠商資訊追蹤，以及成本管理等核心功能。

透過模組化設計與分階段開發，確保系統的可擴展性與維護性。同時重視安全性與權限控制，保護企業重要的圖檔與成本資訊。

預期此系統將大幅提升圖檔管理效率，減少編碼錯誤，並提供完整的成本追蹤機制，為企業帶來顯著的作業效益。

---

## 附錄

### A. 編碼對照表
詳細的客戶代碼、專案代碼、零件類別等對照表

### B. API文件範例
完整的API規格與使用範例

### C. 資料庫結構圖
詳細的ERD圖與資料關聯說明

### D. 使用者操作手冊
step-by-step的使用者操作指南

---

**文件結束**