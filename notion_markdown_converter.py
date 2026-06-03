"""
Notion 兼容 Markdown 轉換器
將格式化的文本轉換為 Notion 原生支持的 Markdown 語法
"""

import os
from dotenv import load_dotenv

load_dotenv()


def format_for_notion(text: str) -> str:
    """
    將文本格式化為 Notion 兼容的 Markdown。

    Notion 支持的語法：
    - 標題（#, ##, ###）
    - 粗體（**text**）
    - 斜體（*text*）
    - 列表（- 或數字）
    - 引用（> 或 ```code```）
    - 分隔線（---）

    Args:
        text: 原始文本

    Returns:
        Notion 兼容的 Markdown
    """

    try:
        from groq import Groq

        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("❌ GROQ_API_KEY 未設定")
            return text

        client = Groq(api_key=api_key)

        prompt = """
請將以下文本轉換為 Notion 兼容的 Markdown 格式。

Notion Markdown 支持：
✅ 標題：# ## ###
✅ 粗體：**text**
✅ 斜體：*text*
✅ 刪除線：~~text~~
✅ 列表：- 項目
✅ 有序列表：1. 項目
✅ 引用：> 引用文字
✅ 代碼：`code`
✅ 代碼塊：```code```
✅ 分隔線：---

❌ 不支持：複雜的嵌套列表、表格、HTML、複雜的縮進

優化建議：
1. 避免深度嵌套（最多 2 層）
2. 用簡單的 - 或 1. 列表
3. 重點信息用 **粗體** 突出
4. 避免過度縮進
5. 保持清晰的段落分隔
6. 如果有 4+ 層級嵌套，改用平面結構

原始文本：
{text}

請輸出 Notion 兼容的 Markdown。保留所有信息，只改進格式以適配 Notion。
"""

        print("🔄 正在轉換為 Notion 兼容格式...")

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt.format(text=text),
                }
            ],
            temperature=0.5,
            max_tokens=2048,
        )

        notion_markdown = response.choices[0].message.content
        print("✅ 轉換完成")

        return notion_markdown

    except Exception as e:
        print(f"❌ 轉換失敗: {e}")
        return text


def demo_conversion():
    """演示 Notion Markdown 轉換"""

    sample_text = """# 越南服飾店推薦
## 簡介
越南服飾店非常多，這邊推薦你必去的服飾店。每一間都要逛超久，以下是三家必去的店鋪。

## 推薦店鋪
- **第一家：11G**
  - 越南最大的買手電之一
  - 價格低到買不完，可以花一整個下午都在這邊
  - 基本上所有的越南品牌都在這裡，真的會買不完
  - 二樓還有咖啡廳，累了還可以休息
  - **重點**：價格都是1000有找
  - 建議：第一天就來這邊，這樣就少很多時間去找各種品牌

- **第二家：CPG**
  - 總共有兩家，就在正面跟對面
  - 這邊的風格偏高級時裝，但是價格都落在1000上下
  - 超級多的外國人都在這裡直接掃貨帶走

- **第三家：RM**
  - 這家超厲害，咖啡複合式的輔食店
  - 越南咖啡真的很好喝，一直喝不停
  - **重點**：價格超級便宜
  - 這邊的衣服都是比較有名的品牌設計師

## 結語
這三家店鋪是越南必去的服飾店，保證讓你買不停。"""

    print("=" * 70)
    print("🔄 Notion Markdown 轉換演示")
    print("=" * 70)

    print("\n📝 原始 Markdown:")
    print(sample_text[:300] + "...\n")

    notion_markdown = format_for_notion(sample_text)

    print("\n✅ Notion 兼容版本:")
    print("=" * 70)
    print(notion_markdown)
    print("=" * 70)

    # 保存結果
    with open("notion_compatible.md", "w", encoding="utf-8") as f:
        f.write(notion_markdown)

    print("\n💾 已保存至 notion_compatible.md")

    return notion_markdown


if __name__ == "__main__":
    demo_conversion()
