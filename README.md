# 知識工廠 LINE Bot 系統

## 📁 專案結構

```
cloud_project/
├── README.md (本檔案)
├── CLAUDE.md (開發規範)
├── requirements.txt (Python 依賴)
├── .env (API 金鑰配置)
│
├── 核心模組/
│   ├── knowledge_processor.py (知識萃取)
│   ├── video_downloader.py (視頻下載)
│   ├── audio_processor.py (語音轉文字)
│   ├── text_formatter.py (文本格式化)
│   ├── notion_markdown_converter.py (Notion 轉換)
│   ├── markdown_to_notion_blocks.py (Block 生成)
│   ├── line_bot_handler.py (LINE 訊息處理)
│   ├── line_bot_server.py (Webhook 伺服器)
│   └── config.py (配置)
│
├── 管道程式/
│   ├── phase2_test_lite.py (Phase 2 簡化版)
│   ├── phase2_pipeline.py (Phase 2 完整版)
│   ├── phase3_pipeline.py (Phase 3 完整版)
│   └── phase3_notion_sync.py (Notion 同步)
│
├── 工具/
│   ├── check_notion_schema.py (驗證 Notion)
│   └── start_bot_final.ps1 (啟動腳本)
│
├── 文檔/
│   ├── LINE_BOT_SETUP.md (LINE Bot 詳細指南)
│   ├── NGROK_WEBHOOK_GUIDE.md (Webhook 完整指南)
│   ├── NGROK_WEBHOOK_QUICK.md (Webhook 快速參考)
│   └── TROUBLESHOOTING.md (故障排除)
│
└── 資料夾/
    ├── audio/ (語音檔案)
    └── downloads/ (下載的視頻)
```

---

## 🚀 快速啟動

### 一行命令

```powershell
powershell -ExecutionPolicy Bypass -File "c:\Users\yanchangtung\OneDrive\桌面\cloud_project\start_bot_final.ps1"
```

然後選擇 `1` (同時啟動 Flask + ngrok)

### 預期結果

- **Flask 視窗**: 顯示 `Running on http://0.0.0.0:5000`
- **ngrok 視窗**: 顯示 `Forwarding https://abc123.ngrok.io -> http://localhost:5000`

---

## 🔗 Webhook 設置完整流程

### Step 1️⃣: 複製 ngrok URL

在 ngrok 視窗中找到這一行：
```
Forwarding    https://abc123.ngrok.io -> http://localhost:5000
```

複製 `https://abc123.ngrok.io`

### Step 2️⃣: 進入 LINE Developers Console

1. 訪問 https://developers.line.biz/
2. 登入你的帳號
3. 選擇 **Provider** 和 **Channel**

### Step 3️⃣: 設置 Webhook URL

1. 進入 **設定** 標籤
2. 找到 **Webhook URL** 欄位
3. 輸入完整 URL：
   ```
   https://abc123.ngrok.io/webhook
                    ↑
                替換成你的 URL
   ```
4. 點擊 **驗證**

### Step 4️⃣: 啟用 Webhook

1. 找到 **Webhook 使用** 選項
2. 切換為 **啟用**
3. 點擊 **儲存**

### Step 5️⃣: 測試

在 LINE 中發送任何訊息或連結：
```
https://www.instagram.com/reel/DXbHADVDWbe/
```

等待 30 秒... 應該會收到卡片回應！ ✅

---

## 📊 系統工作流程

```
用戶在 LINE 發送 IG Reels 連結
    ↓
LINE Webhook 呼叫你的應用 (https://abc123.ngrok.io/webhook)
    ↓
Flask 伺服器接收請求 (line_bot_server.py)
    ↓
LINE 訊息處理 (line_bot_handler.py)
    ↓
視頻下載 (video_downloader.py)
    ↓
語音轉文字 (audio_processor.py + Groq Whisper)
    ↓
知識萃取 (knowledge_processor.py + Groq API)
    ↓
AI 文本格式化 (text_formatter.py)
    ↓
Notion 兼容轉換 (notion_markdown_converter.py)
    ↓
Block 結構生成 (markdown_to_notion_blocks.py)
    ↓
Notion 同步 (phase3_notion_sync.py)
    ↓
Flex Message 回應 (line_bot_handler.py)
    ↓
用戶在 LINE 看到卡片 ✅
```

---

## 🔑 環境變數設置 (.env)

確保 `.env` 檔案中包含：

```env
# Groq API
GROQ_API_KEY=gsk_...

# Notion
NOTION_API_KEY=ntn_...
NOTION_DATABASE_ID=372d1126aac4...

# LINE Bot
LINE_CHANNEL_ACCESS_TOKEN=...
LINE_CHANNEL_SECRET=...

# Python 編碼
PYTHONIOENCODING=utf-8
```

---

## 📚 詳細文檔

| 文檔 | 用途 |
|------|------|
| **README.md** | 本檔案 - 專案概覽 |
| **LINE_BOT_SETUP.md** | LINE Bot 完整設置指南 |
| **NGROK_WEBHOOK_GUIDE.md** | Webhook 原理和設置細節 |
| **NGROK_WEBHOOK_QUICK.md** | Webhook 快速參考 |
| **TROUBLESHOOTING.md** | 問題解決指南 |
| **CLAUDE.md** | 開發規範和架構 |

---

## ✅ 驗證系統就緒

### 檢查所有組件

```cmd
# 1. Python
py -3.11 --version
應該看到: Python 3.11.x

# 2. ngrok
C:\Users\yanchangtung\ngrok\ngrok.exe --version
應該看到: ngrok version 3.39.5

# 3. Flask
py -3.11 -c "import flask; print('OK')"
應該看到: OK

# 4. 依賴
py -3.11 -m pip list | findstr groq

# 5. .env
dir .env
應該看到: .env 檔案存在
```

---

## 🎯 常見操作

### 啟動系統

```powershell
powershell -ExecutionPolicy Bypass -File start_bot_final.ps1
```

### 只啟動 Flask (本地開發)

```cmd
set PYTHONIOENCODING=utf-8
py -3.11 line_bot_server.py
```

### 只啟動 ngrok (Flask 已運行)

```cmd
C:\Users\yanchangtung\ngrok\ngrok.exe http 5000
```

### 檢查 Notion 同步

```cmd
py -3.11 check_notion_schema.py
```

---

## 🔧 故障排除

### 常見問題和解決方案

**Q: Flask 啟動失敗?**
```cmd
py -3.11 -m pip install -r requirements.txt
```

**Q: ngrok 找不到?**
```cmd
C:\Users\yanchangtung\ngrok\ngrok.exe --version
```

**Q: Webhook 驗證失敗?**
1. 確認 Flask 正在運行
2. 確認 ngrok 正在運行
3. 確認 URL 複製正確
4. 檢查 .env 中是否有 LINE_CHANNEL_SECRET

**Q: LINE 沒有收到訊息?**
1. 檢查 Webhook 是否啟用
2. 查看 Flask 視窗的日誌
3. 確認連結有效

詳見 **TROUBLESHOOTING.md**

---

## 📝 重要事項

### Webhook URL 會改變

每次重啟 ngrok，URL 都會改變。需要在 LINE Developers 中更新。

**解決方案:**
1. 重啟 ngrok 時記下新 URL
2. 更新 LINE Developers 中的 Webhook URL
3. 或升級到 ngrok Pro 獲得固定 URL

### 保持運行中

啟動後請勿關閉任何視窗，除非完成測試。

---

## 🚀 成功指標

當你看到這些時，系統已就緒：

✅ Flask: `Running on http://0.0.0.0:5000`
✅ ngrok: `Forwarding https://... -> http://localhost:5000`
✅ LINE Developers: Webhook 驗證 ✅
✅ LINE: 發送訊息後收到回應

---

## 🎉 現在就開始

```powershell
powershell -ExecutionPolicy Bypass -File start_bot_final.ps1
```

選擇 `1` → 等待兩個視窗打開 → 複製 URL → 設置 Webhook → 測試！

祝你使用愉快！🚀
