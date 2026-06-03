"""
Phase 3 - Notion 自動同步模組
(Phase 3 - Notion Integration)

功能：
1. 連結 Notion 資料庫
2. 自動同步知識卡片
3. 建立定期爬蟲任務
4. 生成每週知識週報
"""

import os
import json
from typing import Optional, Dict, Any
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class NotionSync:
    """Notion 資料庫同步管理器"""

    def __init__(self, notion_token: Optional[str] = None, database_id: Optional[str] = None):
        """
        初始化 Notion 同步器。

        Args:
            notion_token: Notion Integration Token
            database_id: Notion 資料庫 ID
        """
        self.notion_token = notion_token or os.getenv("NOTION_API_KEY")
        self.database_id = database_id or os.getenv("NOTION_DATABASE_ID")
        self.api_version = "2022-06-28"
        self.base_url = "https://api.notion.com/v1"

        if not self.notion_token or not self.database_id:
            print("⚠️ 未設定 Notion 認證信息")
            print("   需要：NOTION_API_KEY 和 NOTION_DATABASE_ID")

    def sync_knowledge_card(self, card: Dict[str, Any]) -> Optional[str]:
        """
        將知識卡片同步至 Notion。

        Args:
            card: 知識卡片字典（來自 Phase 1/2）

        Returns:
            Notion 頁面 ID，或 None
        """
        if not self.notion_token or not self.database_id:
            print("❌ Notion 認證信息缺失")
            return None

        try:
            import requests

            print(f"   📤 正在同步至 Notion...")

            # 構建 Notion 頁面屬性
            properties = {
                "標題": {
                    "title": [{"text": {"content": card.get("title", "未命名")}}]
                },
                "TLDR": {
                    "rich_text": [{"text": {"content": card["summary"].get("tldr", "")}}]
                },
                "領域": {
                    "select": {"name": card["summary"].get("domain_category", "其他")}
                },
                "標籤": {
                    "multi_select": [
                        {"name": tag} for tag in card["summary"].get("tags", [])
                    ]
                },
                "來源": {
                    "select": {"name": str(card.get("source_platform", "unknown")).replace("_", "")}
                },
                "原始連結": {
                    "url": card.get("original_url", "")
                },
                "信心度": {
                    "number": float(card["summary"].get("confidence_score", 0))
                },
                "建立時間": {
                    "date": {"start": card.get("created_at", datetime.utcnow().isoformat())[:10]}
                },
            }

            # 構建 Notion API 請求
            headers = {
                "Authorization": f"Bearer {self.notion_token}",
                "Content-Type": "application/json",
                "Notion-Version": self.api_version,
            }

            # 獲取原始內容並進行完整的格式化流程
            raw_content = card.get(
                "raw_content",
                card.get("content", {}).get("audio_transcript", ""),
            )

            # 第 1 步：AI 文本結構化
            formatted_markdown = raw_content
            try:
                from text_formatter import format_text_with_ai
                formatted_markdown = format_text_with_ai(raw_content)
                print(f"   ✅ Step 1: AI 文本結構化完成")
            except Exception as e:
                print(f"   ⚠️ AI 格式化失敗: {e}")

            # 第 2 步：Notion 兼容轉換
            notion_markdown = formatted_markdown
            try:
                from notion_markdown_converter import format_for_notion
                notion_markdown = format_for_notion(formatted_markdown)
                print(f"   ✅ Step 2: Notion 兼容轉換完成")
            except Exception as e:
                print(f"   ⚠️ Notion 轉換失敗: {e}")

            # 第 3 步：轉換為 Notion Block 結構（實現真正的格式化顯示）
            content_blocks = [
                {
                    "object": "block",
                    "type": "heading_2",
                    "heading_2": {
                        "rich_text": [
                            {
                                "type": "text",
                                "text": {"content": "📋 詳細內容"},
                            }
                        ]
                    },
                }
            ]

            try:
                from markdown_to_notion_blocks import parse_markdown_to_blocks
                markdown_blocks = parse_markdown_to_blocks(notion_markdown)
                content_blocks.extend(markdown_blocks)
                print(f"   ✅ Step 3: 轉換為 {len(markdown_blocks)} 個 Notion blocks")
            except Exception as e:
                print(f"   ⚠️ Block 轉換失敗: {e}")
                # 如果轉換失敗，回退為普通段落
                content_blocks.append(
                    {
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [
                                {
                                    "type": "text",
                                    "text": {"content": notion_markdown[:2000]},
                                }
                            ]
                        },
                    }
                )

            payload = {
                "parent": {"database_id": self.database_id},
                "properties": properties,
                "children": content_blocks,
            }

            # 發送請求
            response = requests.post(
                f"{self.base_url}/pages",
                headers=headers,
                json=payload,
            )

            if response.status_code in [200, 201]:
                page_id = response.json().get("id")
                print(f"   ✅ 同步成功: {page_id}")
                return page_id
            else:
                print(f"   ❌ 同步失敗: {response.status_code}")
                print(f"   錯誤: {response.text[:200]}")
                return None

        except ImportError:
            print("   ❌ requests 未安裝")
            print("   💡 請執行: pip install requests")
            return None
        except Exception as e:
            print(f"   ❌ 錯誤: {e}")
            return None

    def get_database_schema(self) -> Optional[Dict[str, Any]]:
        """
        獲取 Notion 資料庫結構。

        返回資料庫的屬性列表，用於驗證兼容性。
        """
        if not self.notion_token or not self.database_id:
            return None

        try:
            import requests

            headers = {
                "Authorization": f"Bearer {self.notion_token}",
                "Notion-Version": self.api_version,
            }

            response = requests.get(
                f"{self.base_url}/databases/{self.database_id}",
                headers=headers,
            )

            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ 無法獲取資料庫: {response.status_code}")
                return None

        except Exception as e:
            print(f"❌ 錯誤: {e}")
            return None


def sync_batch_cards(cards: list[Dict[str, Any]]) -> Dict[str, int]:
    """
    批量同步多個知識卡片。

    Args:
        cards: 知識卡片列表

    Returns:
        統計結果 {'成功': count, '失敗': count}
    """

    syncer = NotionSync()
    stats = {"成功": 0, "失敗": 0}

    print(f"\n📤 正在批量同步 {len(cards)} 個知識卡片...")
    print("=" * 70)

    for i, card in enumerate(cards, 1):
        print(f"\n[{i}/{len(cards)}] {card.get('title', '未命名')}")

        page_id = syncer.sync_knowledge_card(card)
        if page_id:
            stats["成功"] += 1
        else:
            stats["失敗"] += 1

    print("\n" + "=" * 70)
    print(f"✅ 同步完成: {stats['成功']} 成功, {stats['失敗']} 失敗")

    return stats


def create_weekly_report(cards: list[Dict[str, Any]]) -> Dict[str, Any]:
    """
    生成每週知識週報。

    統計：
    - 總知識點數
    - 各領域分佈
    - 熱門標籤
    - 平均信心度

    Args:
        cards: 知識卡片列表

    Returns:
        週報統計
    """

    if not cards:
        return {}

    report = {
        "生成時間": datetime.utcnow().isoformat(),
        "總卡片數": len(cards),
        "領域統計": {},
        "平均信心度": 0,
        "熱門標籤": {},
        "內容來源": {},
    }

    total_confidence = 0
    all_tags = {}
    platforms = {}

    for card in cards:
        # 領域統計
        domain = card["summary"].get("domain_category", "其他")
        report["領域統計"][domain] = report["領域統計"].get(domain, 0) + 1

        # 信心度
        confidence = card["summary"].get("confidence_score", 0)
        total_confidence += confidence

        # 標籤
        for tag in card["summary"].get("tags", []):
            all_tags[tag] = all_tags.get(tag, 0) + 1

        # 來源
        platform = card.get("source_platform", "unknown")
        platforms[platform] = platforms.get(platform, 0) + 1

    # 計算平均
    report["平均信心度"] = total_confidence / len(cards) if cards else 0

    # 排序標籤
    report["熱門標籤"] = dict(
        sorted(all_tags.items(), key=lambda x: x[1], reverse=True)[:10]
    )

    report["內容來源"] = platforms

    return report


if __name__ == "__main__":
    print("=" * 70)
    print("Phase 3 - Notion 同步模組")
    print("=" * 70)

    print("\n此模組提供：")
    print("  1. NotionSync 類 - Notion API 集成")
    print("  2. sync_batch_cards() - 批量同步")
    print("  3. create_weekly_report() - 週報生成")

    print("\n所需環境變數：")
    print("  - NOTION_API_KEY")
    print("  - NOTION_DATABASE_ID")

    print("\n詳見程式碼註釋")
