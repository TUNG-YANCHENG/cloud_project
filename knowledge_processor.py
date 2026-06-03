"""
知識萃取與分類引擎 (Knowledge Extraction & Classification Engine)
使用 Groq API 進行多模態分析與結構化知識提煉（免費、快速、無需付款方式）
"""

import json
import os
from typing import Dict, Any, Optional
from datetime import datetime
from groq import Groq

from config import GROQ_MODEL, GROQ_API_KEY, DEFAULT_DOMAINS, MOCK_THREADS_DATA, CARD_ID_PREFIX


# ============================================================================
# Gemini System Prompt - 核心 AI 指令
# ============================================================================

KNOWLEDGE_EXTRACTION_PROMPT = """你是一個專業的知識萃取與分類系統。
你的任務是將使用者分享的社群媒體內容（如 Threads 貼文或 IG 短影音）轉化為結構化的知識卡片。

## 輸出格式要求
你 **必須** 以下列 JSON 格式輸出，不要有任何額外文字或說明：

```json
{
  "tldr": "一句話總結（20-30字），簡潔說明這個內容在講什麼核心觀點",
  "key_points": [
    "第一個核心要點（簡潔、具體、可操作）",
    "第二個核心要點",
    "第三個核心要點"
  ],
  "domain_category": "從以下類別中選擇最適合的一個：開發技術、金融股票、音樂吉他",
  "tags": ["標籤1", "標籤2", "標籤3"],
  "confidence_score": 0.85
}
```

## 萃取規則

### TLDR（Too Long; Didn't Read）
- 一句話濃縮精華，20-30 字以內
- 用簡單、直白的語言
- 不要包含來源或作者信息

### Key Points（核心要點）
- 提取 3-5 個最重要的知識點
- 每個要點用 1 句話表達（10-20 字）
- 優先選擇：可操作的建議、數據、新概念、最佳實踐
- 避免：空泛的陳述、重複內容

### Domain Category（領域分類）
- 必須從以下選項中選一個：
  * 開發技術（程式設計、軟體工程、Web/App、資料科學等）
  * 金融股票（投資、理財、股市分析、加密貨幣等）
  * 音樂吉他（音樂理論、吉他技巧、樂器教學等）
  * 健身運動（健身、瑜伽、運動知識、健康訓練等）
  * 食譜料理（食物、烹飪技巧、食材介紹等）
  * 生活建議（生活技巧、心理健康、人際關係等）
  * 教育學習（學習方法、課程推薦、知識分享等）
  * 藝術設計（美術、設計、創意作品等）
  * 旅遊分享（旅行經驗、目的地介紹、旅遊建議等）
  * 科技動態（新聞、產品發佈、科技趨勢等）
- 如果內容涵蓋多個領域，選擇 **最主要** 的領域

### Tags（標籤）
- 3-5 個相關標籤
- 用英文或中文都可以（偏好英文）
- 例如：Python, Backend, API Design, Tax Planning, Guitar Technique 等
- 標籤應該具體、易於搜尋

### Confidence Score（信心度）
- 0.0-1.0 之間的浮點數
- 表示你對分類準確性的信心
- 如果內容清晰明確，給 0.8-1.0
- 如果內容模糊或多領域，給 0.5-0.8

## 注意事項
- ⚠️ **只輸出 JSON，不要有 Markdown 代碼塊或額外說明**
- 如果內容不清楚或無法有效萃取，仍要輸出有效的 JSON，但 confidence_score 要降低
- 保持中立、客觀的分類，不要加入主觀評價

---

以下是待處理的內容，請按上述規則輸出 JSON：
"""


# ============================================================================
# 輔助函數
# ============================================================================

def _fetch_threads_content(url: str) -> Optional[Dict[str, Any]]:
    """
    從 Threads / Instagram URL 獲取內容。

    支持：
    1. Mock 資料（開發用）
    2. 真實 Threads 爬蟲（使用 Playwright）
    3. Instagram Reels 爬蟲

    Args:
        url: Threads / Instagram URL

    Returns:
        包含 title, content, author 的字典，或 None
    """
    # 優先檢查 Mock 資料
    if url in MOCK_THREADS_DATA:
        return MOCK_THREADS_DATA[url]

    # 判斷平台並調用相應爬蟲
    if "threads.com" in url or "threads.net" in url:
        return _fetch_threads_via_playwright(url, debug=True)
    elif "instagram.com" in url or "instagram.net" in url:
        return _fetch_instagram_via_playwright(url, debug=True)

    return {
        "title": "未知貼文",
        "content": f"無法從 {url} 獲取內容，請確保 URL 有效。",
        "author": "Unknown",
        "likes": 0,
    }


def _fetch_threads_via_playwright(url: str, debug: bool = True) -> Optional[Dict[str, Any]]:
    """
    使用 Playwright 爬取真實 Threads 貼文。

    Args:
        url: Threads 貼文 URL

    Returns:
        包含內容的字典，或 None
    """
    try:
        from playwright.sync_api import sync_playwright
        import time

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page.set_viewport_size({"width": 1280, "height": 720})

            print(f"   🌐 正在載入頁面...")
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=30000)
            except:
                page.goto(url, wait_until="load", timeout=30000)

            # 等待內容載入
            time.sleep(2)

            # 提取內容（多種選擇器嘗試）
            try:
                content_text = ""
                author = "Unknown"

                if debug:
                    print(f"   🔍 開始搜尋頁面內容...")

                # 方法 1：從 Meta OpenGraph 標籤提取（最可靠）
                try:
                    og_description = page.get_attribute('meta[property="og:description"]', 'content')
                    if og_description and len(og_description) > 20:
                        content_text = og_description
                        if debug:
                            print(f"   ✅ 從 og:description 獲得內容")
                except:
                    pass

                # 方法 2：直接 DOM 選擇器
                if not content_text:
                    selectors = [
                        'article div[dir="auto"]',
                        'article span[dir="auto"]',
                        'article p',
                        'article div',
                        '[data-testid="post-text"]',
                    ]

                    for selector in selectors:
                        try:
                            elements = page.query_selector_all(selector)
                            if debug and elements:
                                print(f"   ✓ 找到 {selector}: {len(elements)} 個元素")

                            for element in elements:
                                text = element.text_content()
                                if text and len(text) > 20:
                                    if len(text) > 50 or (len(text) > 20 and any(c.isalpha() for c in text)):
                                        content_text = text.strip()
                                        if debug:
                                            print(f"   ✅ 成功: 使用選擇器 '{selector}'")
                                        break

                            if content_text:
                                break
                        except Exception as e:
                            if debug:
                                print(f"   ✗ {selector}: {str(e)[:50]}")
                            continue

                # 提取作者名稱
                try:
                    author_elem = page.query_selector('a[href*="/@"]')
                    if author_elem:
                        author = author_elem.text_content().strip()
                except:
                    pass

                # 取得頁面 title
                try:
                    page_title = page.title()
                except:
                    page_title = "Threads Post"

                # 保存頁面源代碼用於調試
                if debug and not content_text:
                    html_content = page.content()
                    with open("threads_page_debug.html", "w", encoding="utf-8") as f:
                        f.write(html_content)
                    print(f"   💾 頁面源代碼已保存至 threads_page_debug.html")

                browser.close()

                if not content_text:
                    print(f"   ⚠️ 警告：無法提取貼文內容")
                    if debug:
                        print(f"   💡 建議：查看 threads_page_debug.html 找出正確的選擇器")
                    return None

                return {
                    "title": content_text[:80] if len(content_text) > 80 else content_text,
                    "content": content_text,
                    "author": author,
                    "likes": 0,
                    "source": "real_threads",
                    "page_title": page_title
                }
            except Exception as e:
                print(f"   ⚠️ 解析內容失敗: {e}")
                browser.close()
                return None

    except ImportError:
        print("   ❌ Playwright 未安裝。請執行: pip install playwright && playwright install chromium")
        return None
    except Exception as e:
        print(f"   ❌ 爬蟲錯誤: {e}")
        return None


def _fetch_instagram_via_playwright(url: str, debug: bool = True) -> Optional[Dict[str, Any]]:
    """
    使用 Playwright 爬取真實 Instagram Reels 貼文。

    Args:
        url: Instagram 貼文 URL
        debug: 是否輸出調試信息

    Returns:
        包含內容的字典，或 None
    """
    try:
        from playwright.sync_api import sync_playwright
        import time

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page.set_viewport_size({"width": 1280, "height": 720})

            if debug:
                print(f"   🌐 正在載入 Instagram 頁面...")

            try:
                page.goto(url, wait_until="domcontentloaded", timeout=30000)
            except:
                page.goto(url, wait_until="load", timeout=30000)

            # 等待內容載入
            time.sleep(3)

            try:
                content_text = ""
                author = "Unknown"

                if debug:
                    print(f"   🔍 開始搜尋頁面內容...")

                # 方法 1：從 Meta OpenGraph 標籤提取（最可靠）
                # Instagram 使用 og:description 和 og:title
                try:
                    og_title = page.get_attribute('meta[property="og:title"]', 'content')
                    og_description = page.get_attribute('meta[property="og:description"]', 'content')

                    if og_description:
                        content_text = og_description
                        if debug:
                            print(f"   ✅ 從 og:description 獲得內容")

                    if og_title and not content_text:
                        content_text = og_title
                        if debug:
                            print(f"   ✅ 從 og:title 獲得內容")

                except Exception as e:
                    if debug:
                        print(f"   ✗ Meta 標籤提取失敗: {str(e)[:50]}")

                # 方法 2：從文本節點提取
                if not content_text or len(content_text) < 30:
                    try:
                        # Instagram Reels 的 caption 通常在特定的 span 中
                        caption_elem = page.query_selector('span[dir="auto"]')
                        if caption_elem:
                            text = caption_elem.text_content()
                            if text and len(text) > 20:
                                content_text = text
                                if debug:
                                    print(f"   ✅ 從 DOM 獲得內容")
                    except:
                        pass

                # 提取用戶名
                try:
                    # 嘗試從 URL 提取用戶名
                    if "/reel/" in url:
                        # 從 URL 結構取得用戶名提示
                        parts = url.split("/")
                        author = "Instagram User"
                    # 或從頁面提取
                    author_elem = page.query_selector('a[href*="/"]:not([href*="/reel"])')
                    if author_elem:
                        author = author_elem.text_content().strip()
                except:
                    pass

                browser.close()

                if not content_text:
                    print(f"   ⚠️ 警告：無法提取 IG 內容")
                    if debug:
                        print(f"   💡 建議：貼文可能已刪除或需要登入")
                    return None

                return {
                    "title": content_text[:80] if len(content_text) > 80 else content_text,
                    "content": content_text,
                    "author": author,
                    "likes": 0,
                    "source": "instagram",
                    "platform": "instagram"
                }

            except Exception as e:
                if debug:
                    print(f"   ⚠️ 解析內容失敗: {e}")
                browser.close()
                return None

    except ImportError:
        print("   ❌ Playwright 未安裝。請執行: pip install playwright && playwright install chromium")
        return None
    except Exception as e:
        print(f"   ❌ Instagram 爬蟲錯誤: {e}")
        return None


def _call_groq_api(user_content: str) -> Optional[str]:
    """
    調用 Groq API 進行知識萃取與分類。

    Args:
        user_content: 待分析的文本內容

    Returns:
        Groq 的 JSON 回應，或 None（失敗時）
    """
    try:
        # 初始化 Groq API
        api_key = os.getenv("GROQ_API_KEY") or GROQ_API_KEY
        if not api_key:
            raise ValueError("未設定 GROQ_API_KEY 環境變數")

        client = Groq(api_key=api_key)

        # 組合完整的 Prompt
        full_prompt = KNOWLEDGE_EXTRACTION_PROMPT + "\n\n" + user_content

        # 調用 Groq API
        message = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "你是專業的知識萃取與分類系統。請精確按照格式要求輸出 JSON。"
                },
                {
                    "role": "user",
                    "content": full_prompt
                }
            ],
            temperature=0.7,
            max_tokens=1024
        )

        # 提取文本回應
        if message.choices and message.choices[0].message.content:
            return message.choices[0].message.content.strip()

        return None

    except Exception as e:
        print(f"❌ Groq API 錯誤: {e}")
        return None


def _parse_gemini_response(response_text: str) -> Optional[Dict[str, Any]]:
    """
    解析 Gemini 的 JSON 回應。

    Args:
        response_text: Gemini 返回的文本

    Returns:
        解析後的 JSON 字典，或 None
    """
    try:
        # 嘗試清除 Markdown 代碼塊（如果有的話）
        clean_text = response_text
        if clean_text.startswith("```json"):
            clean_text = clean_text[7:]  # 移除 ```json
        if clean_text.startswith("```"):
            clean_text = clean_text[3:]  # 移除 ```
        if clean_text.endswith("```"):
            clean_text = clean_text[:-3]  # 移除末尾的 ```

        clean_text = clean_text.strip()

        # 解析 JSON
        parsed = json.loads(clean_text)

        # 驗證必要欄位
        required_fields = ["tldr", "key_points", "domain_category", "tags"]
        if not all(field in parsed for field in required_fields):
            print(f"⚠️ 缺少必要欄位: {required_fields}")
            return None

        return parsed

    except json.JSONDecodeError as e:
        print(f"❌ JSON 解析錯誤: {e}")
        print(f"   回應內容: {response_text[:200]}...")
        return None


def _generate_card_id() -> str:
    """生成唯一的知識卡片 ID"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{CARD_ID_PREFIX}_{timestamp}"


# ============================================================================
# 主要邏輯
# ============================================================================

def process_knowledge_pipeline(url: str) -> Optional[Dict[str, Any]]:
    """
    完整的知識萃取 Pipeline。

    流程：
    1. 從 URL 獲取社群內容
    2. 透過 Gemini API 進行多模態分析
    3. 結構化輸出知識卡片

    Args:
        url: Threads 或 IG 連結

    Returns:
        結構化的知識卡片 JSON，格式如下：
        {
            "card_id": "KNOW_...",
            "source_platform": "threads",
            "original_url": "...",
            "title": "...",
            "raw_content": "...",
            "summary": {
                "tldr": "...",
                "key_points": [...],
                "domain_category": "...",
                "tags": [...],
                "confidence_score": 0.85
            },
            "created_at": "2026-06-01T15:30:00Z",
            "status": "pending"
        }
    """

    print(f"🔄 開始處理: {url}")

    # Step 1: 獲取原始內容
    print("📥 Step 1: 獲取內容...")
    threads_data = _fetch_threads_content(url)
    if not threads_data:
        print(f"❌ 無法獲取內容")
        return None

    print(f"✅ 成功獲取: {threads_data['title']}")

    # Step 2: 調用 Groq API
    print("🤖 Step 2: 調用 Groq API 進行分析...")

    # 準備待分析的文本內容
    analysis_content = f"""
標題: {threads_data['title']}

內容:
{threads_data['content']}
"""

    groq_response = _call_groq_api(analysis_content)
    if not groq_response:
        print(f"❌ Groq API 調用失敗")
        return None

    print(f"✅ Groq API 回應成功")

    # Step 3: 解析 JSON 回應
    print("📊 Step 3: 解析回應...")
    summary = _parse_gemini_response(groq_response)
    if not summary:
        print(f"❌ 無法解析 Gemini 回應")
        return None

    print(f"✅ 解析成功")

    # Step 4: 構建知識卡片
    print("🎯 Step 4: 構建知識卡片...")

    # 判斷來源平台
    if "instagram.com" in url or "instagram.net" in url:
        source_platform = "instagram"
    else:
        source_platform = "threads"

    knowledge_card = {
        "card_id": _generate_card_id(),
        "source_platform": source_platform,
        "original_url": url,
        "title": threads_data["title"],
        "author": threads_data.get("author", "Unknown"),
        "raw_content": threads_data["content"],
        "summary": summary,
        "created_at": datetime.utcnow().isoformat() + "Z",
        "status": "pending",  # pending -> synced_to_notion
    }

    print(f"✅ 知識卡片生成完成")

    return knowledge_card


# ============================================================================
# 測試 & Demo
# ============================================================================

if __name__ == "__main__":
    # 測試 URL
    test_url = "https://threads.net/example1"

    print("=" * 60)
    print("知識萃取 Pipeline - 演示")
    print("=" * 60)

    result = process_knowledge_pipeline(test_url)

    if result:
        print("\n" + "=" * 60)
        print("📋 輸出結果:")
        print("=" * 60)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("\n❌ 處理失敗")
