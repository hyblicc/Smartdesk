"""File move and rename logic."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from smartdesk.categories import normalize_category
from smartdesk.scanner import DesktopItem


@dataclass
class MoveRecord:
    source: Path
    destination: Path
    category: str
    renamed: bool


def _unique_destination(dest: Path) -> Path:
    if not dest.exists():
        return dest
    stem, suffix = dest.stem, dest.suffix
    parent = dest.parent
    n = 1
    while True:
        candidate = parent / f"{stem}({n}){suffix}"
        if not candidate.exists():
            return candidate
        n += 1


def ensure_category_dirs(root_folder: Path, categories: list[str]) -> None:
    """Create root folder and category subfolders on desktop."""
    root_folder.mkdir(parents=True, exist_ok=True)
    for cat in categories:
        (root_folder / cat).mkdir(parents=True, exist_ok=True)


def organize_items(
    desktop_path: Path,
    items: list[DesktopItem],
    classifications: dict[str, str],
    *,
    root_folder_name: str = "SmartDesk",
    valid_categories: list[str] | None = None,
) -> list[MoveRecord]:
    """Move desktop items into Desktop/<root>/<category>/.

    Keeps the desktop tidy: only one top-level folder plus any unmoved items.
    """
    valid = frozenset(valid_categories) if valid_categories else None
    root_folder = desktop_path / root_folder_name
    categories = list(valid_categories) if valid_categories else list(
        {normalize_category(c, valid) for c in classifications.values()}
    )
    ensure_category_dirs(root_folder, categories)

    records: list[MoveRecord] = []
    for item in items:
        category = normalize_category(classifications.get(item.name, "其他"), valid)
        category_dir = root_folder / category
        category_dir.mkdir(parents=True, exist_ok=True)

        dest = category_dir / item.name
        renamed = dest.exists()
        if renamed:
            dest = _unique_destination(dest)

        shutil.move(str(item.path), str(dest))
        records.append(
            MoveRecord(
                source=item.path,
                destination=dest,
                category=category,
                renamed=renamed,
            )
        )
    return records
