"""
Phase 3 完整管道 - Notion 同步與自動化
(Phase 3 Pipeline - Notion Sync & Automation)

流程：
1. 從多個 URL 爬取內容（Threads / IG）
2. 進行知識萃取（Phase 1/2）
3. 同步至 Notion 資料庫
4. 生成週報
5. 自動化調度
"""

import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()

from phase2_test_lite import process_video_lite
from phase3_notion_sync import NotionSync, sync_batch_cards, create_weekly_report


def process_url_with_knowledge_extraction(url: str, sync_to_notion: bool = True) -> Dict[str, Any]:
    """
    處理單個 URL 並進行知識萃取（LINE Bot 使用）。

    Args:
        url: 要處理的 URL
        sync_to_notion: 是否同步到 Notion

    Returns:
        知識卡片 (dict) 或 None
    """

    try:
        # 處理 URL
        card = process_video_lite(url)

        if not card:
            return None

        # 同步到 Notion（可選）
        if sync_to_notion:
            syncer = NotionSync()
            if syncer.notion_token and syncer.database_id:
                page_id = syncer.sync_knowledge_card(card)
                if page_id:
                    card["notion_page_id"] = page_id
                    card["notion_url"] = f"https://www.notion.so/{page_id}"

        return card

    except Exception as e:
        print(f"❌ 處理 URL 失敗: {e}")
        return None


def process_url_list(urls: List[str], save_results: bool = True) -> List[Dict[str, Any]]:
    """
    處理多個 URL 並返回知識卡片。

    Args:
        urls: URL 列表
        save_results: 是否保存結果

    Returns:
        知識卡片列表
    """

    print("\n" + "=" * 70)
    print("Phase 3 - URL 批量處理")
    print("=" * 70)

    results = []

    for i, url in enumerate(urls, 1):
        print(f"\n📍 [{i}/{len(urls)}] 處理 URL...")
        print(f"   {url[:60]}...")

        try:
            # 處理 URL（可以是 Phase 1 或 Phase 2）
            # 這裡示例使用 Phase 2
            card = process_video_lite(url)

            if card:
                results.append(card)
                print(f"   ✅ 成功")
            else:
                print(f"   ⚠️ 失敗")

        except Exception as e:
            print(f"   ❌ 錯誤: {str(e)[:50]}")

    print("\n" + "=" * 70)
    print(f"✅ 處理完成: {len(results)}/{len(urls)} 成功")

    # 保存結果
    if save_results and results:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = f"phase3_batch_results_{timestamp}.json"
        with open(result_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"💾 結果保存至: {result_file}")

    return results


def full_pipeline(urls: List[str]) -> Dict[str, Any]:
    """
    完整的 Phase 3 管道。

    流程：
    1. 批量爬取並萃取知識
    2. 同步至 Notion
    3. 生成週報

    Args:
        urls: URL 列表

    Returns:
        {
            '知識卡片': [...],
            'Notion同步': {...},
            '週報': {...}
        }
    """

    print("\n" + "=" * 70)
    print("🚀 Phase 3 完整管道")
    print("=" * 70)

    # Step 1: 批量爬取
    print("\n📥 Step 1: 批量爬取並萃取知識...")
    cards = process_url_list(urls)

    if not cards:
        print("❌ 無知識卡片可處理")
        return {}

    # Step 2: 同步至 Notion
    print("\n📤 Step 2: 同步至 Notion...")
    syncer = NotionSync()

    if syncer.notion_token and syncer.database_id:
        sync_stats = sync_batch_cards(cards)
    else:
        print("⚠️ 未設定 Notion 認證，跳過同步")
        sync_stats = {"成功": 0, "失敗": 0}

    # Step 3: 生成週報
    print("\n📊 Step 3: 生成週報...")
    report = create_weekly_report(cards)

    print("\n" + "=" * 70)
    print("✅ Phase 3 管道完成！")
    print("=" * 70)

    result = {
        "卡片數量": len(cards),
        "Notion同步": sync_stats,
        "週報": report,
        "時間": datetime.utcnow().isoformat(),
    }

    return result


def display_report(pipeline_result: Dict[str, Any]):
    """顯示管道結果"""

    print("\n" + "=" * 70)
    print("📊 Phase 3 執行報告")
    print("=" * 70)

    print(f"\n📋 知識卡片: {pipeline_result.get('卡片數量', 0)} 個")

    sync_stats = pipeline_result.get("Notion同步", {})
    print(f"\n📤 Notion 同步:")
    print(f"   ✅ 成功: {sync_stats.get('成功', 0)}")
    print(f"   ❌ 失敗: {sync_stats.get('失敗', 0)}")

    report = pipeline_result.get("週報", {})
    if report:
        print(f"\n📊 週報統計:")
        print(f"   總卡片: {report.get('總卡片數', 0)}")
        print(f"   平均信心度: {report.get('平均信心度', 0):.2f}")

        domains = report.get("領域統計", {})
        if domains:
            print(f"\n   領域分佈:")
            for domain, count in domains.items():
                print(f"      {domain}: {count}")

        tags = report.get("熱門標籤", {})
        if tags:
            print(f"\n   熱門標籤 (Top 5):")
            for tag, count in list(tags.items())[:5]:
                print(f"      {tag}: {count}")

        sources = report.get("內容來源", {})
        if sources:
            print(f"\n   內容來源:")
            for source, count in sources.items():
                print(f"      {source}: {count}")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    print("=" * 70)
    print("Phase 3 - 完整自動化管道")
    print("=" * 70)

    # 示例 URL 列表
    test_urls = [
        "https://www.instagram.com/reel/DXbHADVDWbe/?igsh=cnBlM3psd29vOHpi",
        # 你可以添加更多 URL
    ]

    print(f"\n要處理 {len(test_urls)} 個 URL")
    print("使用 Notion API 同步需要：")
    print("  1. NOTION_API_KEY (在 .env 中設定)")
    print("  2. NOTION_DATABASE_ID (在 .env 中設定)")

    # 執行完整管道
    result = full_pipeline(test_urls)

    # 顯示報告
    if result:
        display_report(result)

        # 保存完整結果
        result_file = "phase3_pipeline_result.json"
        with open(result_file, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\n💾 完整結果已保存至 {result_file}")
