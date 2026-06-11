"""LLM-based semantic classification."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from openai import OpenAI

from smartdesk.categories import DEFAULT_CATEGORIES, normalize_category

if TYPE_CHECKING:
    from smartdesk.scanner import DesktopItem


def classify_items(
    items: list[DesktopItem],
    *,
    api_key: str,
    base_url: str,
    model: str,
    categories: dict[str, str] | None = None,
    language: str = "zh",
    batch_size: int = 50,
) -> dict[str, str]:
    """Return mapping of item name -> category (one of the fixed four)."""
    if not api_key:
        raise ValueError("API_KEY is not set. Configure .env before running.")

    cat_defs = categories or DEFAULT_CATEGORIES
    valid = frozenset(cat_defs)

    client = OpenAI(api_key=api_key, base_url=base_url)
    result: dict[str, str] = {}

    names = [item.name for item in items]
    for i in range(0, len(names), batch_size):
        batch = names[i : i + batch_size]
        prompt = _build_prompt(batch, cat_defs, language)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": _system_prompt(cat_defs, language)},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
        )
        content = response.choices[0].message.content or "{}"
        parsed = _parse_json(content)
        for name, raw_cat in parsed.items():
            result[name] = normalize_category(raw_cat, valid)

    for name in names:
        result.setdefault(name, "其他")

    return result


def _system_prompt(categories: dict[str, str], language: str) -> str:
    if language == "zh":
        cats = "、".join(categories)
        return (
            f"你是桌面整理助手。只能将每个项目分类为以下四类之一：{cats}。"
            "严格根据名称判断，不要读取文件内容。"
            '只返回 JSON：{"文件名": "类别", ...}，类别必须是上述四类名称之一。'
        )
    cats = ", ".join(categories)
    return (
        f"You classify desktop items into exactly one of: {cats}. "
        "Judge by name only. Respond with JSON only: "
        '{"filename": "category", ...}'
    )


def _build_prompt(names: list[str], categories: dict[str, str], language: str) -> str:
    listed = "\n".join(f"- {n}" for n in names)
    if language == "zh":
        rules = "\n".join(f"- {k}：{v}" for k, v in categories.items())
        return (
            "请对以下桌面项目分类。分类规则：\n"
            f"{rules}\n\n"
            f"待分类项目：\n{listed}\n\n"
            "返回 JSON，键为原始名称，值为类别名（必须是四类之一）。"
        )
    rules = "\n".join(f"- {k}: {v}" for k, v in categories.items())
    return f"Rules:\n{rules}\n\nItems:\n{listed}\n\nReturn JSON mapping name to category."


def _parse_json(content: str) -> dict[str, str]:
    text = content.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1] if len(lines) > 2 else lines)
    try:
        data = json.loads(text)
        return {str(k): str(v) for k, v in data.items()}
    except json.JSONDecodeError:
        return {}
