# Oracle Cloud Always Free 部署指南

## 📋 準備工作

### 1. 創建 Oracle Cloud 賬戶
- 訪問 https://www.oracle.com/cloud/free/
- 點擊 **"Start for free"**
- 註冊（會要求信用卡驗證，但不會扣費）
- 完成驗證

### 2. 準備必要的檔案
已準備好的檔案：
- `requirements.txt` - Python 依賴
- `app.py` - 主應用
- `.env` - 環境變數（保持本地）

---

## 🚀 部署步驟

### 步驟 1：建立 Compute Instance（虛擬機）

1. 登入 Oracle Cloud Console
2. 點擊 **"Compute" → "Instances"**
3. 點擊 **"Create Instance"**

#### 配置選項：
```
• Image: Ubuntu 22.04 (Always Free eligible)
• Shape: Ampere (ARM) - A1 Compute
  - 4 OCPU (免費)
  - 24 GB RAM (免費)
• Storage: 46 GB (免費)
• Network: 創建新的 VCN
```

4. 下載 **SSH 金鑰**（保存好！）
5. 點擊 **"Create"** 等待 2-3 分鐘

### 步驟 2：連接到 Instance

在本地開啟終端：

```bash
# Windows PowerShell / Git Bash
cd 下載金鑰的路徑
ssh -i 金鑰文件名.key ubuntu@實例的公開IP
```

或用 PuTTY / MobaXterm 連接（圖形界面）

### 步驟 3：安裝必要軟體

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv git
```

### 步驟 4：上傳代碼

**方式 A：使用 Git（推薦）**
```bash
# 在雲端 instance 上
git clone https://github.com/你的用戶名/cloud_project.git
cd cloud_project
```

**方式 B：使用 SCP（複製文件）**
```bash
# 從本地
scp -i 金鑰.key -r ./cloud_project ubuntu@公開IP:/home/ubuntu/
```

### 步驟 5：設置 Python 環境

```bash
# 進入項目目錄
cd cloud_project

# 建立虛擬環境
python3 -m venv venv
source venv/bin/activate

# 安裝依賴
pip install -r requirements.txt
```

### 步驟 6：設置環境變數

```bash
# 建立 .env 文件
nano .env
```

輸入以下內容（替換為你的密鑰）：
```
LINE_CHANNEL_ACCESS_TOKEN=你的token
LINE_CHANNEL_SECRET=你的secret
GROQ_API_KEY=你的groq_key
NOTION_API_KEY=你的notion_key
NOTION_DATABASE_ID=你的database_id
```

按 `Ctrl+O` 保存，`Ctrl+X` 退出

### 步驟 7：配置防火牆

```bash
# 允許端口 5000
sudo ufw allow 22/tcp
sudo ufw allow 5000/tcp
sudo ufw enable
```

或在 Oracle Cloud Console 的 **Security List** 中添加：
- Protocol: TCP
- Destination Port Range: 5000

### 步驟 8：使用 Systemd 啟動應用（後台運行）

```bash
# 建立 systemd 服務文件
sudo nano /etc/systemd/system/line-bot.service
```

輸入以下內容：
```ini
[Unit]
Description=LINE Bot Service
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/cloud_project
Environment="PATH=/home/ubuntu/cloud_project/venv/bin"
ExecStart=/home/ubuntu/cloud_project/venv/bin/python app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

保存（Ctrl+O, Ctrl+X）

```bash
# 啟用服務
sudo systemctl daemon-reload
sudo systemctl enable line-bot
sudo systemctl start line-bot

# 檢查狀態
sudo systemctl status line-bot

# 查看日誌
sudo journalctl -u line-bot -f
```

### 步驟 9：獲取公開 IP 並設置 DNS（可選）

1. 在 Oracle Cloud Console 找到實例的 **公開 IP**
2. 如果有域名，可配置 DNS A 記錄指向此 IP
3. 或直接使用 IP: `http://公開IP:5000`

### 步驟 10：更新 LINE Bot Webhook 設置

1. 進入 [LINE Developers](https://developers.line.biz)
2. 進入你的 Channel → Messaging API
3. 找到 **Webhook URL**
4. 設置為：
   ```
   http://你的IP地址:5000/webhook
   或
   https://你的域名/webhook （如果有域名）
   ```
5. 點擊 **Verify** 並 **Enable**

### 步驟 11：測試

從 LINE 發送一個 Instagram/Threads URL：
```
https://www.instagram.com/reel/DXbHADVDWbe/
```

應該會：
- ✅ 收到知識卡片
- ✅ 自動同步到 Notion
- ✅ LINE 回覆消息

---

## 🔧 常見命令

```bash
# 查看應用日誌
sudo journalctl -u line-bot -f

# 重啟應用
sudo systemctl restart line-bot

# 停止應用
sudo systemctl stop line-bot

# 編輯 .env 文件
nano .env

# 查看實例公開 IP
hostname -I
```

---

## 💰 成本

- **完全免費**（Always Free Tier）
- 4 OCPU + 24GB RAM + 46GB 存儲 = 永久免費
- 無使用量限制

---

## 🚨 故障排除

### 應用無法啟動
```bash
sudo journalctl -u line-bot -n 50  # 查看最後 50 行日誌
```

### 無法連接到 Webhook
1. 檢查防火牆：`sudo ufw status`
2. 檢查 Security List：Oracle Cloud Console → VCN → Security List
3. 確保端口 5000 開放

### 環境變數無法載入
```bash
# 檢查 .env 文件位置
cat /home/ubuntu/cloud_project/.env

# 確保權限正確
sudo chown ubuntu:ubuntu /home/ubuntu/cloud_project/.env
```

---

## 📚 更新代碼

如果要更新代碼：

```bash
cd /home/ubuntu/cloud_project

# 如果用 Git
git pull

# 如果用手動上傳
# scp -i 金鑰.key 新文件 ubuntu@IP:/home/ubuntu/cloud_project/

# 重啟應用
sudo systemctl restart line-bot
```

---

## ✅ 完成檢查清單

- [ ] Oracle Cloud 賬戶已創建
- [ ] Instance 已創建並運行
- [ ] SSH 連接正常
- [ ] Python 環境已安裝
- [ ] 代碼已上傳
- [ ] 依賴已安裝（pip install -r requirements.txt）
- [ ] .env 文件已配置
- [ ] Systemd 服務已啟用
- [ ] 防火牆已配置
- [ ] LINE Webhook URL 已更新
- [ ] 測試成功！

---

有任何問題，告訴我！🚀
