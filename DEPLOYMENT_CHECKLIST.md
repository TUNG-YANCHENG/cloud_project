# ✅ Oracle Cloud 部署檢查清單

## 📦 已準備的文件

```
✅ requirements.txt       - Python 依賴列表
✅ app.py               - 主應用入口
✅ line_bot_server.py   - Flask Webhook 伺服器
✅ .env                 - 環境變數（你本地的）
```

## 🔐 需要的 API 密鑰

在部署前確認你有：

```
□ LINE_CHANNEL_ACCESS_TOKEN      從 LINE Developers 取得
□ LINE_CHANNEL_SECRET            從 LINE Developers 取得
□ GROQ_API_KEY                   從 Groq 控制台取得
□ NOTION_API_KEY                 從 Notion 取得
□ NOTION_DATABASE_ID             你的 Notion 數據庫 ID
```

## 📋 部署前準備

### 1. 本地驗證（可選）

確保本地測試通過：
```bash
cd cloud_project
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
# 應該顯示 "Running on 0.0.0.0:5000"
```

### 2. Git 準備（推薦）

如果使用 Git 部署：
```bash
# 在你的 GitHub 上建立私人 repo
git init
git add .
git commit -m "Initial commit for cloud deployment"
git remote add origin https://github.com/你的用戶名/cloud_project.git
git push -u origin main
```

### 3. 收集信息

準備好以下信息：
```
□ SSH 金鑰文件（download key.key）
□ Oracle Cloud Instance 公開 IP
□ 所有 API 密鑰（見上方）
```

## 🚀 部署步驟

### 步驟 1：建立 Oracle Cloud Instance
**時間：5 分鐘**

- [ ] 訪問 https://www.oracle.com/cloud/free/
- [ ] 創建賬戶（需要信用卡驗證）
- [ ] 建立 Compute Instance（Ubuntu 22.04）
- [ ] 下載 SSH 金鑰並保存

### 步驟 2：連接到 Instance
**時間：2 分鐘**

```bash
ssh -i ~/Downloads/key.key ubuntu@你的IP
```

- [ ] SSH 連接成功

### 步驟 3：安裝依賴
**時間：5 分鐘**

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv git
```

- [ ] 安裝完成

### 步驟 4：上傳代碼
**時間：2 分鐘**

方式 A（Git）：
```bash
git clone https://github.com/你的用戶名/cloud_project.git
cd cloud_project
```

方式 B（SCP）：
```bash
scp -i ~/Downloads/key.key -r ./cloud_project ubuntu@IP:/home/ubuntu/
cd /home/ubuntu/cloud_project
```

- [ ] 代碼已上傳

### 步驟 5：配置環境
**時間：3 分鐘**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

- [ ] 虛擬環境已設置

### 步驟 6：設置 API 密鑰
**時間：5 分鐘**

```bash
nano .env
```

輸入：
```
LINE_CHANNEL_ACCESS_TOKEN=你的token
LINE_CHANNEL_SECRET=你的secret
GROQ_API_KEY=你的key
NOTION_API_KEY=你的key
NOTION_DATABASE_ID=你的id
```

按 `Ctrl+O` 保存，`Ctrl+X` 退出

- [ ] .env 文件已配置

### 步驟 7：設置 Systemd 服務
**時間：3 分鐘**

```bash
sudo nano /etc/systemd/system/line-bot.service
```

複製完整內容從 ORACLE_CLOUD_DEPLOYMENT.md 中的 systemd 部分

```bash
sudo systemctl daemon-reload
sudo systemctl enable line-bot
sudo systemctl start line-bot
sudo systemctl status line-bot
```

- [ ] Systemd 服務已啟用

### 步驟 8：配置防火牆
**時間：1 分鐘**

```bash
sudo ufw allow 22/tcp
sudo ufw allow 5000/tcp
sudo ufw --force enable
```

- [ ] 防火牆已配置

### 步驟 9：更新 LINE Webhook
**時間：3 分鐘**

1. 取得公開 IP：
```bash
hostname -I | awk '{print $1}'
```

2. 進入 LINE Developers → Webhook URL
```
http://你的IP:5000/webhook
```

3. 點擊 **Verify** 然後 **Enable**

- [ ] Webhook URL 已更新

### 步驟 10：測試
**時間：2 分鐘**

從 LINE 發送：
```
https://www.instagram.com/reel/DXbHADVDWbe/
```

檢查：
- [ ] 收到知識卡片
- [ ] Notion 自動同步
- [ ] LINE 回覆消息

## 📊 總計時間

- 準備：5 分鐘
- 部署：20 分鐘
- 測試：2 分鐘
- **總計：27 分鐘**

## 🔧 部署後操作

### 查看日誌
```bash
sudo journalctl -u line-bot -f
```

### 重啟應用
```bash
sudo systemctl restart line-bot
```

### 更新代碼
```bash
cd /home/ubuntu/cloud_project
git pull  # 如果用 Git
sudo systemctl restart line-bot
```

### 更新 API 密鑰
```bash
nano /home/ubuntu/cloud_project/.env
sudo systemctl restart line-bot
```

## ✅ 完成！

部署完成後，你的 LINE Bot 將：
- ✅ 24/7 運行
- ✅ 自動接收 Webhook
- ✅ 自動同步到 Notion
- ✅ 自動回覆 LINE
- ✅ **完全免費**

無需再在本地開啟服務器！🎉

---

有任何問題，查看 ORACLE_CLOUD_DEPLOYMENT.md 的故障排除部分
