"""
將 Markdown 轉換為 Notion Block 結構
使 Notion 能正確渲染格式化的內容（標題、列表、粗體等）
"""

import re
from typing import List, Dict, Any


def parse_markdown_to_blocks(markdown_text: str) -> List[Dict[str, Any]]:
    """
    將 Markdown 文本轉換為 Notion Block 結構。

    支持的元素：
    - # 標題 1
    - ## 標題 2
    - ### 標題 3
    - **粗體** 和 *斜體*
    - - 列表項
    - 1. 有序列表
    - > 引用
    - `代碼`

    Args:
        markdown_text: Markdown 格式的文本

    Returns:
        Notion block 列表
    """

    blocks = []
    lines = markdown_text.split("\n")
    i = 0

    while i < len(lines):
        line = lines[i]

        # 跳過空行
        if not line.strip():
            i += 1
            continue

        # 標題 1
        if line.startswith("# "):
            title = line[2:].strip()
            blocks.append(_create_heading_block(title, 1))
            i += 1

        # 標題 2
        elif line.startswith("## "):
            title = line[3:].strip()
            blocks.append(_create_heading_block(title, 2))
            i += 1

        # 標題 3
        elif line.startswith("### "):
            title = line[4:].strip()
            blocks.append(_create_heading_block(title, 3))
            i += 1

        # 分隔線
        elif line.strip() in ("---", "***", "___"):
            blocks.append(
                {
                    "object": "block",
                    "type": "divider",
                    "divider": {},
                }
            )
            i += 1

        # 引用
        elif line.startswith("> "):
            quote = line[2:].strip()
            blocks.append(_create_quote_block(quote))
            i += 1

        # 無序列表
        elif line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                item_text = lines[i][2:].strip()
                items.append(item_text)
                i += 1

            for item in items:
                blocks.append(_create_bulleted_list_block(item))

        # 有序列表
        elif re.match(r"^\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                item_text = re.sub(r"^\d+\. ", "", lines[i]).strip()
                items.append(item_text)
                i += 1

            for item in items:
                blocks.append(_create_numbered_list_block(item))

        # 代碼塊
        elif line.startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # 跳過結尾的 ```

            code_content = "\n".join(code_lines).strip()
            blocks.append(_create_code_block(code_content))

        # 普通段落
        else:
            # 收集連續的非特殊行
            paragraph_lines = []
            while (
                i < len(lines)
                and lines[i].strip()
                and not lines[i].startswith(("#", "-", ">", "```"))
                and not re.match(r"^\d+\. ", lines[i])
            ):
                paragraph_lines.append(lines[i])
                i += 1

            if paragraph_lines:
                paragraph_text = " ".join(paragraph_lines)
                blocks.append(_create_paragraph_block_with_formatting(paragraph_text))

    return blocks


def _create_heading_block(text: str, level: int) -> Dict[str, Any]:
    """建立標題 block"""
    heading_type = f"heading_{level}"
    return {
        "object": "block",
        "type": heading_type,
        heading_type: {
            "rich_text": [{"type": "text", "text": {"content": text}}]
        },
    }


def _create_paragraph_block_with_formatting(text: str) -> Dict[str, Any]:
    """建立段落 block，支持粗體和斜體"""
    rich_text_array = _parse_inline_formatting(text)

    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {"rich_text": rich_text_array},
    }


def _parse_inline_formatting(text: str) -> List[Dict[str, Any]]:
    """
    解析內聯格式化（粗體、斜體）。

    返回 Notion rich_text 陣列
    """
    rich_text = []
    pattern = r"(\*\*.*?\*\*|\*.*?\*|~~.*?~~|`.*?`)"

    parts = re.split(pattern, text)

    for part in parts:
        if not part:
            continue

        # 粗體
        if part.startswith("**") and part.endswith("**"):
            content = part[2:-2]
            rich_text.append(
                {
                    "type": "text",
                    "text": {"content": content},
                    "annotations": {"bold": True},
                }
            )
        # 斜體
        elif part.startswith("*") and part.endswith("*"):
            content = part[1:-1]
            rich_text.append(
                {
                    "type": "text",
                    "text": {"content": content},
                    "annotations": {"italic": True},
                }
            )
        # 刪除線
        elif part.startswith("~~") and part.endswith("~~"):
            content = part[2:-2]
            rich_text.append(
                {
                    "type": "text",
                    "text": {"content": content},
                    "annotations": {"strikethrough": True},
                }
            )
        # 代碼
        elif part.startswith("`") and part.endswith("`"):
            content = part[1:-1]
            rich_text.append(
                {
                    "type": "text",
                    "text": {"content": content},
                    "annotations": {"code": True},
                }
            )
        # 普通文本
        else:
            if part.strip():
                rich_text.append(
                    {
                        "type": "text",
                        "text": {"content": part},
                    }
                )

    return rich_text if rich_text else [{"type": "text", "text": {"content": ""}}]


def _create_bulleted_list_block(text: str) -> Dict[str, Any]:
    """建立無序列表 block"""
    rich_text = _parse_inline_formatting(text)

    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {"rich_text": rich_text},
    }


def _create_numbered_list_block(text: str) -> Dict[str, Any]:
    """建立有序列表 block"""
    rich_text = _parse_inline_formatting(text)

    return {
        "object": "block",
        "type": "numbered_list_item",
        "numbered_list_item": {"rich_text": rich_text},
    }


def _create_quote_block(text: str) -> Dict[str, Any]:
    """建立引用 block"""
    rich_text = _parse_inline_formatting(text)

    return {
        "object": "block",
        "type": "quote",
        "quote": {"rich_text": rich_text},
    }


def _create_code_block(text: str) -> Dict[str, Any]:
    """建立代碼塊 block"""
    return {
        "object": "block",
        "type": "code",
        "code": {
            "rich_text": [{"type": "text", "text": {"content": text}}],
            "language": "text",
        },
    }


def demo_conversion():
    """演示 Markdown 到 Notion blocks 的轉換"""

    markdown = """# 越南服飾店推薦

## 簡介
越南服飾店非常多，這邊推薦你必去的服飾店。

## 推薦店鋪

- **第一家：11G** - 越南最大的買手店
  - 價格低廉，可以花一整個下午
  - 所有越南品牌都在這裡

- **第二家：CPG** - 高級時裝
  - 價格在1000上下
  - 外國人都在這裡掃貨

- **第三家：RM** - 咖啡複合式
  - 越南咖啡很好喝
  - **價格超級便宜**

## 重點
> 建議第一天就來這邊，節省時間"""

    print("=" * 70)
    print("📝 Markdown 到 Notion Blocks 轉換演示")
    print("=" * 70)

    blocks = parse_markdown_to_blocks(markdown)

    print(f"\n✅ 轉換成功！生成 {len(blocks)} 個 blocks\n")

    for i, block in enumerate(blocks, 1):
        block_type = block.get("type", "unknown")
        print(f"{i}. {block_type.upper()}")

        if block_type in ("heading_1", "heading_2", "heading_3"):
            content = (
                block[block_type].get("rich_text", [{}])[0].get("text", {}).get("content", "")
            )
            print(f"   → {content}\n")

        elif block_type == "paragraph":
            content = (
                block["paragraph"].get("rich_text", [{}])[0].get("text", {}).get("content", "")
            )
            print(f"   → {content}\n")

    print("=" * 70)
    print("這些 blocks 將在 Notion 中正確渲染為格式化的內容！")
    print("=" * 70)

    return blocks


if __name__ == "__main__":
    demo_conversion()
