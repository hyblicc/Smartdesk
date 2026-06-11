"""Fixed category definitions and normalization."""

from __future__ import annotations

# 默认四类分区（LLM 只能从中选择）
DEFAULT_CATEGORIES: dict[str, str] = {
    "工具": "直播软件、编程开发工具、IDE、编辑器等生产力/创作工具",
    "游戏": "各类游戏客户端、游戏平台及游戏相关快捷方式",
    "文件": "图片、文档、表格、PDF、PPT、压缩包等文件资料",
    "其他": "日常社交与娱乐软件，如微信、QQ、网易云音乐、浏览器等",
}

VALID_CATEGORY_NAMES = frozenset(DEFAULT_CATEGORIES)


def normalize_category(raw: str, valid: frozenset[str] | set[str] | None = None) -> str:
    """Map LLM output to a valid category name."""
    allowed = frozenset(valid) if valid is not None else VALID_CATEGORY_NAMES
    name = raw.strip()
    if name in allowed:
        return name

    # 常见别名 / 子类名归并
    aliases: dict[str, str] = {
        "工具软件": "工具",
        "开发": "工具",
        "编程": "工具",
        "直播": "工具",
        "软件": "工具",
        "文档": "文件",
        "图片": "文件",
        "照片": "文件",
        "资料": "文件",
        "影音": "其他",
        "音乐": "其他",
        "社交": "其他",
        "娱乐": "其他",
        "快捷方式": "其他",
    }
    if name in aliases and aliases[name] in allowed:
        return aliases[name]

    for cat in allowed:
        if cat in name or name in cat:
            return cat

    return "其他" if "其他" in allowed else next(iter(allowed))
