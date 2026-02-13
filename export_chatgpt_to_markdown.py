#!/usr/bin/env python3
"""Convert ChatGPT export conversations.json into per-conversation Markdown files.

Usage:
    python export_chatgpt_to_markdown.py \
        --input /path/to/conversations.json \
        --output ./chat_exports
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


def slugify(text: str, max_length: int = 80) -> str:
    """Create a filesystem-safe slug."""
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text).strip("-")
    return text[:max_length] or "conversation"


def format_timestamp(ts: Any) -> str:
    """Format unix seconds timestamp as local datetime string."""
    if ts is None:
        return "unknown"
    try:
        return datetime.fromtimestamp(float(ts)).strftime("%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError, OSError):
        return "unknown"


def extract_message_content(message_node: dict[str, Any]) -> str:
    """Extract text from a single ChatGPT message node."""
    message = message_node.get("message")
    if not isinstance(message, dict):
        return ""

    content = message.get("content", {})
    parts = content.get("parts", []) if isinstance(content, dict) else []

    text_parts: list[str] = []
    for part in parts:
        if isinstance(part, str):
            text_parts.append(part)
        elif isinstance(part, dict):
            # Some export variants store richer objects in parts.
            if "text" in part and isinstance(part["text"], str):
                text_parts.append(part["text"])
            elif "content" in part and isinstance(part["content"], str):
                text_parts.append(part["content"])

    return "\n".join(text_parts).strip()


def iter_sorted_messages(conversation: dict[str, Any]) -> list[dict[str, Any]]:
    """Return message nodes sorted by create_time."""
    mapping = conversation.get("mapping", {})
    if not isinstance(mapping, dict):
        return []

    nodes: list[dict[str, Any]] = []
    for node in mapping.values():
        if not isinstance(node, dict):
            continue
        if not isinstance(node.get("message"), dict):
            continue
        content = extract_message_content(node)
        if not content:
            continue
        nodes.append(node)

    nodes.sort(key=lambda n: (n.get("message", {}).get("create_time") is None, n.get("message", {}).get("create_time", 0)))
    return nodes


def role_from_node(node: dict[str, Any]) -> str:
    """Return readable role label."""
    author = node.get("message", {}).get("author", {})
    role = author.get("role") if isinstance(author, dict) else "unknown"
    role_map = {
        "user": "User",
        "assistant": "Assistant",
        "system": "System",
        "tool": "Tool",
    }
    return role_map.get(str(role).lower(), str(role).capitalize())


def conversation_to_markdown(conversation: dict[str, Any]) -> str:
    """Convert one conversation object to markdown text."""
    title = conversation.get("title") or "Untitled Conversation"
    create_time = format_timestamp(conversation.get("create_time"))
    update_time = format_timestamp(conversation.get("update_time"))

    lines = [
        f"# {title}",
        "",
        f"- Conversation ID: `{conversation.get('id', 'unknown')}`",
        f"- Created: {create_time}",
        f"- Updated: {update_time}",
        "",
        "---",
        "",
    ]

    for node in iter_sorted_messages(conversation):
        role = role_from_node(node)
        timestamp = format_timestamp(node.get("message", {}).get("create_time"))
        content = extract_message_content(node)
        lines.append(f"## {role} ({timestamp})")
        lines.append("")
        lines.append(content)
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def convert_all(input_path: Path, output_dir: Path) -> int:
    """Convert all conversations in JSON export and return count."""
    with input_path.open("r", encoding="utf-8") as f:
        conversations = json.load(f)

    if not isinstance(conversations, list):
        raise ValueError("Input JSON must be a list of conversations.")

    output_dir.mkdir(parents=True, exist_ok=True)

    written = 0
    for idx, conv in enumerate(conversations, start=1):
        if not isinstance(conv, dict):
            continue
        title = conv.get("title") or f"conversation-{idx:04d}"
        file_name = f"{idx:04d}_{slugify(title)}.md"
        md = conversation_to_markdown(conv)
        (output_dir / file_name).write_text(md, encoding="utf-8")
        written += 1

    return written


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="ChatGPT conversations.json를 대화별 Markdown 파일로 변환합니다."
    )
    parser.add_argument("--input", required=True, type=Path, help="conversations.json 경로")
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Markdown 파일을 저장할 디렉터리",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    count = convert_all(args.input, args.output)
    print(f"완료: {count}개의 대화를 Markdown으로 저장했습니다. -> {args.output}")


if __name__ == "__main__":
    main()
