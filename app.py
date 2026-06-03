#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LINE Bot 主應用 - 用於雲端部署
"""

import os
import sys
from dotenv import load_dotenv
from line_bot_server import app

# 載入環境變數
load_dotenv()

if __name__ == "__main__":
    # Oracle Cloud 或其他雲端部署時使用
    port = int(os.environ.get("PORT", 5000))
    host = "0.0.0.0"
    
    print("=" * 70)
    print("LINE Bot 應用啟動")
    print("=" * 70)
    print(f"🚀 運行於 {host}:{port}")
    print("=" * 70)
    
    app.run(host=host, port=port, debug=False)
