"""Desktop file scanner."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

SYSTEM_FILES = {"desktop.ini", "thumbs.db"}


@dataclass
class DesktopItem:
    name: str
    path: Path
    is_dir: bool
    is_shortcut: bool


def scan_desktop(
    desktop_path: Path,
    *,
    skip_names: set[str] | None = None,
) -> list[DesktopItem]:
    """Scan top-level desktop entries, excluding system files and skip_names."""
    if not desktop_path.exists():
        raise FileNotFoundError(f"Desktop path not found: {desktop_path}")

    excluded = {n.lower() for n in (skip_names or set())}

    items: list[DesktopItem] = []
    for entry in desktop_path.iterdir():
        if entry.name.lower() in SYSTEM_FILES:
            continue
        if entry.name.startswith("."):
            continue
        if entry.name.lower() in excluded:
            continue

        items.append(
            DesktopItem(
                name=entry.name,
                path=entry,
                is_dir=entry.is_dir(),
                is_shortcut=entry.suffix.lower() == ".lnk",
            )
        )
    return items
