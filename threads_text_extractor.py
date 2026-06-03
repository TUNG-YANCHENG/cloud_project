"""
Threads 文本提取模組
用於提取沒有視頻的 Threads post 的文本內容
"""

import json
from typing import Optional, Dict, Any
from urllib.parse import urlparse


def extract_threads_text(url: str) -> Optional[str]:
    """
    從 Threads URL 提取文本內容。

    當視頻下載失敗時使用此方法提取 post 的文本。

    Args:
        url: Threads URL

    Returns:
        提取的文本，或 None
    """

    try:
        import requests
        from bs4 import BeautifulSoup

        print("   🔍 嘗試提取 Threads 文本內容...")

        # 設置請求頭
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        # 發送請求
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        # 解析 HTML
        soup = BeautifulSoup(response.content, 'html.parser')

        # 嘗試找到文本內容
        # Threads 通常將文本放在特定的 meta tag 或 div 中

        # 方法 1: 從 og:description 獲取
        og_desc = soup.find('meta', property='og:description')
        if og_desc and og_desc.get('content'):
            text = og_desc['content']
            if text and len(text) > 10:
                print(f"   ✅ 從 og:description 提取: {len(text)} 字元")
                return text

        # 方法 2: 從 title 獲取
        title_tag = soup.find('meta', property='og:title')
        if title_tag and title_tag.get('content'):
            text = title_tag['content']
            if text and len(text) > 5:
                print(f"   ✅ 從 title 提取: {len(text)} 字元")
                return text

        # 方法 3: 從文章內容爬取
        article = soup.find('article')
        if article:
            # 取出所有文本
            text = article.get_text(separator=' ', strip=True)
            if text and len(text) > 10:
                # 清理過多的空白
                text = ' '.join(text.split())
                print(f"   ✅ 從 article 提取: {len(text)} 字元")
                return text

        # 方法 4: 提取所有段落文本
        paragraphs = soup.find_all('p')
        if paragraphs:
            text = ' '.join([p.get_text(strip=True) for p in paragraphs])
            if text and len(text) > 10:
                text = ' '.join(text.split())  # 清理空白
                print(f"   ✅ 從段落提取: {len(text)} 字元")
                return text

        print("   ⚠️ 無法提取文本內容")
        return None

    except ImportError as e:
        print(f"   ⚠️ 缺少依賴: {e}")
        print("   💡 請執行: pip install requests beautifulsoup4")
        return None
    except Exception as e:
        print(f"   ⚠️ 提取失敗: {str(e)[:100]}")
        return None


def is_threads_url(url: str) -> bool:
    """
    檢查 URL 是否為 Threads URL。

    Args:
        url: URL

    Returns:
        True 如果是 Threads URL
    """
    return "threads.com" in url or "threads.net" in url


def clean_threads_text(text: str, max_length: int = 5000) -> str:
    """
    清理和規範化 Threads 文本。

    Args:
        text: 原始文本
        max_length: 最大長度

    Returns:
        清理後的文本
    """

    # 移除過多的空白
    text = ' '.join(text.split())

    # 限制長度
    if len(text) > max_length:
        text = text[:max_length] + "..."

    return text


if __name__ == "__main__":
    # 測試
    test_url = "https://www.threads.com/@melitaelaborate900/post/DZCXoWtm30U"

    print("=" * 70)
    print("🔍 Threads 文本提取測試")
    print("=" * 70)
    print(f"URL: {test_url}")
    print("")

    if is_threads_url(test_url):
        text = extract_threads_text(test_url)
        if text:
            print(f"\n📄 提取的文本:")
            print(text[:500])
        else:
            print("\n❌ 未能提取文本")
    else:
        print("不是 Threads URL")
