# 🚀 快速部署參考

## 5 分鐘快速指南

### 1. Oracle Cloud 註冊（3 分鐘）
```
https://www.oracle.com/cloud/free/
→ 註冊 → 綁定信用卡 → 創建 Account
```

### 2. 建立 Instance（2 分鐘）
```
Console → Compute → Instances → Create Instance
• 選擇 Ubuntu 22.04
• 形狀：A1 Compute (4 OCPU)
• 下載 SSH 金鑰
```

### 3. SSH 連接
```bash
ssh -i key.key ubuntu@your.public.ip
```

### 4. 一鍵部署腳本
```bash
# 複製並貼上整個腳本到終端

#!/bin/bash
set -e

# 系統更新
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv git

# 下載代碼
cd /home/ubuntu
git clone https://github.com/you/cloud_project.git
cd cloud_project

# Python 環境
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 配置 .env（編輯這個）
cat > .env << 'ENVFILE'
LINE_CHANNEL_ACCESS_TOKEN=你的token
LINE_CHANNEL_SECRET=你的secret
GROQ_API_KEY=你的key
NOTION_API_KEY=你的key
NOTION_DATABASE_ID=你的id
ENVFILE

# Systemd 服務
sudo tee /etc/systemd/system/line-bot.service > /dev/null << 'SERVICEFILE'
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
SERVICEFILE

# 啟動服務
sudo systemctl daemon-reload
sudo systemctl enable line-bot
sudo systemctl start line-bot
sudo systemctl status line-bot

# 防火牆
sudo ufw allow 22/tcp
sudo ufw allow 5000/tcp
sudo ufw --force enable

echo "✅ 部署完成！"
echo "Webhook URL: http://$(hostname -I | awk '{print $1}'):5000/webhook"
```

### 5. 更新 LINE Webhook URL
```
LINE Developers Console
→ Webhook URL: http://你的IP:5000/webhook
→ Verify & Enable
```

### 6. 測試
從 LINE 發送 Instagram URL → 應該收到回覆 ✅

---

## 🔍 常用命令

```bash
# 查看狀態
sudo systemctl status line-bot

# 查看日誌
sudo journalctl -u line-bot -f

# 重啟
sudo systemctl restart line-bot

# 查看 IP
hostname -I
```

---

## 📋 需要的信息

部署前準備好：
- [ ] LINE_CHANNEL_ACCESS_TOKEN
- [ ] LINE_CHANNEL_SECRET
- [ ] GROQ_API_KEY
- [ ] NOTION_API_KEY
- [ ] NOTION_DATABASE_ID

---

完整指南見 `ORACLE_CLOUD_DEPLOYMENT.md`
