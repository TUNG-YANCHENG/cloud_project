"""
LINE Bot Webhook 服務器
接收 LINE 訊息，觸發知識萃取，回應用戶
"""

import os
import json
from flask import Flask, request, abort
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


@app.route("/webhook", methods=["POST"])
def webhook():
    """
    LINE Webhook 端點

    接收 LINE 發送的事件
    """

    try:
        from line_bot_handler import LineBotHandler
        from phase3_pipeline import process_url_with_knowledge_extraction

        # 獲取簽名進行驗證
        signature = request.headers.get("X-Line-Signature", "")
        body = request.get_data(as_text=True)

        handler = LineBotHandler()

        # 驗證簽名
        if not handler.validate_signature(body, signature):
            print("❌ 簽名驗證失敗")
            abort(403)

        # 解析 LINE 事件
        events = json.loads(body).get("events", [])

        for event in events:
            print(f"\n📥 接收事件: {event.get('type')}")

            # 解析訊息
            parsed = handler.parse_line_event(event)
            if not parsed:
                continue

            user_id = parsed["user_id"]
            url = parsed["url"]

            print(f"   👤 用戶: {user_id}")
            print(f"   🔗 URL: {url}")

            # 觸發知識萃取
            print(f"   ⏳ 正在處理 URL...")

            try:
                # 執行完整的知識萃取管道
                card = process_url_with_knowledge_extraction(url)

                if not card:
                    # 處理失敗
                    text_msg = {
                        "type": "text",
                        "text": "❌ 無法處理此連結\n\n請確認:\n1. 連結是有效的\n2. 是 Instagram Reels 或 Threads 的連結",
                    }

                    handler.send_message(user_id, [text_msg])
                    continue

                # 構建回應訊息
                messages = []

                # 1. Flex Message (格式化卡片)
                flex_msg = handler.create_flex_message(card)
                messages.append(flex_msg)

                # 2. 文字回應 (含 Notion 連結)
                text_response = handler.create_text_response(card)
                text_msg = {"type": "text", "text": text_response}
                messages.append(text_msg)

                # 發送訊息
                handler.send_message(user_id, messages)

                print(f"   ✅ 已發送 {len(messages)} 條訊息")

            except Exception as e:
                print(f"   ❌ 處理失敗: {e}")

                # 發送錯誤訊息
                error_msg = {
                    "type": "text",
                    "text": f"❌ 處理過程中出錯\n\n錯誤: {str(e)[:50]}",
                }

                handler.send_message(user_id, [error_msg])

        return "OK", 200

    except json.JSONDecodeError:
        print("❌ 無效的 JSON")
        abort(400)
    except Exception as e:
        print(f"❌ 處理 webhook 時出錯: {e}")
        abort(500)


@app.route("/health", methods=["GET"])
def health():
    """健康檢查端點"""
    return {"status": "healthy"}, 200


@app.route("/", methods=["GET"])
def index():
    """首頁"""
    return {
        "name": "知識工廠 LINE Bot",
        "version": "3.1",
        "webhook": "/webhook",
        "health": "/health",
    }, 200


def run_server(port: int = 5000, debug: bool = True):
    """
    運行 Flask 服務器

    Args:
        port: 服務器端口
        debug: 是否啟用調試模式
    """

    print("=" * 70)
    print("LINE Bot Webhook 服務器")
    print("=" * 70)

    print(f"\n🚀 服務器啟動於 http://localhost:{port}")
    print(f"\n📌 Webhook 端點: http://localhost:{port}/webhook")
    print(f"   (使用 ngrok 暴露此端點給 LINE)")

    print(f"\n💡 使用 ngrok 的步驟:")
    print(f"   1. 安裝 ngrok: https://ngrok.com")
    print(f"   2. 運行: ngrok http {port}")
    print(f"   3. 複製顯示的 URL (e.g., https://abc123.ngrok.io)")
    print(f"   4. 在 LINE Developers 中設定 Webhook URL:")
    print(f"      https://your-ngrok-url/webhook")

    print("\n" + "=" * 70)
    print("等待訊息...")
    print("=" * 70 + "\n")

    app.run(host="0.0.0.0", port=port, debug=debug)


if __name__ == "__main__":
    run_server(port=5000, debug=True)
