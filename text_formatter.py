"""
文本結構化格式化工具
自動將逐字稿或長文本轉換為結構化、易讀的格式
"""

import os
from dotenv import load_dotenv

load_dotenv()


def format_text_with_ai(text: str, for_notion: bool = True) -> str:
    """
    使用 Groq AI 將文本自動結構化為易讀格式。

    Args:
        text: 原始文本（如語音逐字稿）
        for_notion: 是否格式化為 Notion 兼容的 Markdown（預設 True）

    Returns:
        結構化後的文本
    """

    try:
        from groq import Groq

        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("❌ GROQ_API_KEY 未設定")
            return text

        client = Groq(api_key=api_key)

        # 格式化 Prompt
        format_prompt = """
請將以下文本進行結構化格式化，使其易於閱讀。

要求：
1. 添加清晰的標題和子標題
2. 按邏輯分段落
3. 使用項目列表表示多項內容
4. 突出重點信息
5. 修正錯別字和標點
6. 使用 Markdown 格式（使用 #、##、###、- 等）
7. 保留所有原始信息
8. 不要添加額外內容，只改進格式

文本內容：
{text}

請輸出結構化後的 Markdown 格式文本。
"""

        print("🤖 正在進行文本結構化...")

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": format_prompt.format(text=text),
                }
            ],
            temperature=0.5,
            max_tokens=2048,
        )

        formatted_text = response.choices[0].message.content
        print("✅ 文本結構化完成")

        return formatted_text

    except Exception as e:
        print(f"❌ 格式化失敗: {e}")
        return text


def format_knowledge_card_content(card: dict) -> dict:
    """
    為知識卡片的原始內容進行格式化。

    Args:
        card: 知識卡片字典

    Returns:
        更新了 formatted_content 欄位的卡片
    """

    if "raw_content" in card and card["raw_content"]:
        original_content = card["raw_content"]
        formatted_content = format_text_with_ai(original_content)

        # 添加格式化後的內容到卡片
        card["formatted_content"] = formatted_content

    return card


def demo_formatting():
    """演示文本格式化功能"""

    # 示例文本（與 IG Reels 逐字稿相同）
    sample_text = """越南服飾店怎麼逛越南很大小店非常多這邊推薦你必去的服飾店每一間都要逛超久的第一家11G越南最大的買手電之一價格低到買不完可以花一整個下午都在這邊基本上所有的越南品牌都在這裡真的會買不完二樓還有咖啡廳累了還可以休息重點價格都是1000有找建議第一天就來這邊這樣就少很多時間去找各種品牌第二家CPG總共有兩家就在正面跟對面這邊的風格偏高級時裝但是价格都落在1000上下超级多的外国人都在这里直接扫货带走结果自己的手也不小心打开了清包第三家RM这家超厉害咖啡复合式的辅食店越南咖啡真的很好喝一直喝不停重点是价格超级便宜这边的衣服都是比较有名的品牌设计师价格通常会比刚刚那两间贵一点也是两层楼逛跑逛满都是时装周会出现的衣服品牌设计主打一个明星舞台的试衣间还有各种的包包香水下一篇越南品牌店推荐分享当地平台必逛服饰店"""

    print("=" * 70)
    print("📝 文本結構化演示")
    print("=" * 70)

    print("\n📋 原始文本（摘錄前 200 字）：")
    print(sample_text[:200] + "...")

    print("\n" + "=" * 70)
    print("🔄 正在結構化...")
    print("=" * 70)

    formatted = format_text_with_ai(sample_text)

    print("\n✅ 結構化結果：")
    print("=" * 70)
    print(formatted)
    print("=" * 70)

    return formatted


if __name__ == "__main__":
    result = demo_formatting()

    # 保存結果
    with open("formatted_text_demo.md", "w", encoding="utf-8") as f:
        f.write(result)

    print("\n💾 結果已保存至 formatted_text_demo.md")
