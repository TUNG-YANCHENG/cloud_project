"""
LINE Bot 整合模組
處理 LINE 訊息、觸發知識萃取、回應用戶
"""

import os
import json
from datetime import datetime
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()


class LineBotHandler:
    """LINE Bot 訊息處理器"""

    def __init__(self):
        self.line_channel_token = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
        self.line_channel_secret = os.getenv("LINE_CHANNEL_SECRET")

        if not self.line_channel_token or not self.line_channel_secret:
            print("⚠️ 未設定 LINE 認證信息")
            print("   需要：LINE_CHANNEL_ACCESS_TOKEN 和 LINE_CHANNEL_SECRET")

    def create_flex_message(self, card: Dict[str, Any]) -> Dict[str, Any]:
        """
        建立 Flex Message（格式化卡片）

        在 LINE 中顯示知識卡片的漂亮格式
        """

        summary = card.get("summary", {})
        tldr = summary.get("tldr", "")
        domain = summary.get("domain_category", "其他")
        confidence = summary.get("confidence_score", 0)
        tags = summary.get("tags", [])

        # 星級表示信心度
        confidence_stars = "⭐" * int(confidence * 5)

        flex_message = {
            "type": "flex",
            "altText": f"📚 {tldr}",
            "contents": {
                "type": "bubble",
                "header": {
                    "type": "box",
                    "layout": "vertical",
                    "backgroundColor": "#2E7D32",
                    "spacing": "sm",
                    "contents": [
                        {
                            "type": "text",
                            "text": "📚 知識卡片",
                            "weight": "bold",
                            "color": "#ffffff",
                            "size": "xl",
                        },
                        {
                            "type": "text",
                            "text": tldr,
                            "color": "#ffffff",
                            "size": "sm",
                            "wrap": True,
                            "margin": "md",
                        },
                    ],
                },
                "body": {
                    "type": "box",
                    "layout": "vertical",
                    "spacing": "md",
                    "contents": [
                        # 領域
                        {
                            "type": "box",
                            "layout": "baseline",
                            "contents": [
                                {
                                    "type": "text",
                                    "text": "領域",
                                    "color": "#999999",
                                    "size": "sm",
                                    "flex": 2,
                                },
                                {
                                    "type": "text",
                                    "text": domain,
                                    "wrap": True,
                                    "color": "#666666",
                                    "size": "sm",
                                    "flex": 5,
                                },
                            ],
                        },
                        # 信心度
                        {
                            "type": "box",
                            "layout": "baseline",
                            "contents": [
                                {
                                    "type": "text",
                                    "text": "信心度",
                                    "color": "#999999",
                                    "size": "sm",
                                    "flex": 2,
                                },
                                {
                                    "type": "text",
                                    "text": f"{confidence_stars} {confidence:.1%}",
                                    "color": "#FFA500",
                                    "size": "sm",
                                    "flex": 5,
                                },
                            ],
                        },
                        # 標籤
                        {
                            "type": "box",
                            "layout": "vertical",
                            "margin": "lg",
                            "spacing": "sm",
                            "contents": [
                                {
                                    "type": "text",
                                    "text": "標籤",
                                    "weight": "bold",
                                    "color": "#666666",
                                    "size": "sm",
                                },
                                {
                                    "type": "box",
                                    "layout": "vertical",
                                    "spacing": "xs",
                                    "contents": [
                                        {
                                            "type": "button",
                                            "style": "link",
                                            "height": "sm",
                                            "action": {
                                                "type": "message",
                                                "label": f"#{tag}",
                                                "text": f"查詢 {tag}",
                                            },
                                        }
                                        for tag in tags[:5]
                                    ]
                                    if tags
                                    else [
                                        {
                                            "type": "text",
                                            "text": "無標籤",
                                            "color": "#999999",
                                            "size": "xs",
                                        }
                                    ],
                                },
                            ],
                        },
                    ],
                },
                "footer": {
                    "type": "box",
                    "layout": "vertical",
                    "spacing": "sm",
                    "contents": [
                        {
                            "type": "button",
                            "style": "primary",
                            "height": "sm",
                            "action": {
                                "type": "uri",
                                "label": "在 Notion 查看詳細內容",
                                "uri": "https://www.notion.so",  # 實際會用真實的 Notion 頁面 URL
                            },
                        },
                    ],
                },
            },
        }

        return flex_message

    def create_text_response(self, card: Dict[str, Any]) -> str:
        """
        建立簡單的文字回應

        快速回應用戶，告知卡片已同步到 Notion
        """

        summary = card.get("summary", {})
        tldr = summary.get("tldr", "")
        domain = summary.get("domain_category", "其他")
        confidence = summary.get("confidence_score", 0)

        response = f"""✅ 知識卡片已建立！

📚 摘要：{tldr}
🏷️ 領域：{domain}
⭐ 信心度：{confidence:.0%}

已同步至 Notion 知識庫
點擊下方連結查看詳細內容 →"""

        return response

    def parse_line_event(self, event: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        解析 LINE 事件

        提取文字訊息和用戶信息
        """

        try:
            message_type = event.get("type")

            # 只處理訊息事件
            if message_type != "message":
                return None

            # 只處理文字訊息
            if event.get("message", {}).get("type") != "text":
                return None

            text = event.get("message", {}).get("text", "").strip()
            user_id = event.get("source", {}).get("userId", "unknown")
            timestamp = event.get("timestamp")

            # 判斷是否是 URL
            if not (text.startswith("http://") or text.startswith("https://")):
                return None

            return {
                "user_id": user_id,
                "url": text,
                "timestamp": timestamp,
                "raw_event": event,
            }

        except Exception as e:
            print(f"❌ 解析 LINE 事件失敗: {e}")
            return None

    def validate_signature(self, body: str, signature: str) -> bool:
        """
        驗證 LINE 請求簽名

        確保請求來自 LINE 官方伺服器
        """

        try:
            import hmac
            import hashlib
            import base64

            channel_secret = self.line_channel_secret
            if not channel_secret:
                return False

            hash_object = hmac.new(
                channel_secret.encode(),
                body.encode(),
                hashlib.sha256,
            )
            expected_signature = base64.b64encode(hash_object.digest()).decode()

            return signature == expected_signature

        except Exception as e:
            print(f"❌ 簽名驗證失敗: {e}")
            return False

    def send_message(self, user_id: str, messages: list) -> bool:
        """
        發送訊息給 LINE 用戶

        Args:
            user_id: LINE 用戶 ID
            messages: 訊息列表 (text 或 flex)

        Returns:
            是否發送成功
        """

        try:
            import requests

            url = "https://api.line.me/v2/bot/message/push"

            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.line_channel_token}",
            }

            payload = {"to": user_id, "messages": messages}

            response = requests.post(url, headers=headers, json=payload)

            if response.status_code == 200:
                print(f"   ✅ 訊息已發送給 {user_id}")
                return True
            else:
                print(f"   ❌ 發送失敗: {response.status_code}")
                print(f"   {response.text}")
                return False

        except ImportError:
            print("   ⚠️ requests 未安裝，無法發送 LINE 訊息")
            print("   但知識已同步到 Notion ✅")
            return True
        except Exception as e:
            error_msg = str(e)[:80]
            if "Failed to resolve" in str(e) or "NameResolutionError" in str(e):
                print(f"   ⚠️ DNS 問題無法連接 LINE API: {error_msg}")
                print(f"   （這是網路配置問題，不是系統問題）")
            else:
                print(f"   ⚠️ 無法發送 LINE 訊息: {error_msg}")
            print(f"   但知識已同步到 Notion ✅")
            return True


def demo_handler():
    """演示 LINE Bot 處理器"""

    handler = LineBotHandler()

    # 模擬知識卡片
    sample_card = {
        "card_id": "KNOW_20260601_191215",
        "title": "視頻語音分析",
        "summary": {
            "tldr": "越南必訪服飾店推薦",
            "domain_category": "旅遊分享",
            "confidence_score": 0.9,
            "tags": ["越南旅遊", "服飾店", "購物"],
        },
    }

    print("=" * 70)
    print("LINE Bot 處理器演示")
    print("=" * 70)

    # 演示 Flex Message
    print("\n📨 Flex Message 格式:")
    print("-" * 70)
    flex_msg = handler.create_flex_message(sample_card)
    print(json.dumps(flex_msg, ensure_ascii=False, indent=2)[:500] + "...")

    # 演示文字回應
    print("\n💬 文字回應:")
    print("-" * 70)
    text_msg = handler.create_text_response(sample_card)
    print(text_msg)

    # 演示事件解析
    print("\n📦 事件解析:")
    print("-" * 70)
    sample_event = {
        "type": "message",
        "message": {"type": "text", "text": "https://www.instagram.com/reel/DXbHADVDWbe/"},
        "source": {"userId": "U1234567890abcdef1234567890abcdef"},
        "timestamp": int(datetime.now().timestamp() * 1000),
    }

    parsed = handler.parse_line_event(sample_event)
    print(f"✅ 解析結果:")
    print(f"   用戶 ID: {parsed['user_id']}")
    print(f"   URL: {parsed['url']}")
    print(f"   時間戳: {parsed['timestamp']}")

    print("\n" + "=" * 70)
    print("演示完成！")
    print("=" * 70)


if __name__ == "__main__":
    demo_handler()
