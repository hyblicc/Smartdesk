"""Desktop icon position management via Windows Shell APIs.

Note: Windows does not expose a stable public API for per-icon coordinates.
This module is a placeholder for registry/ListView-based implementation.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from smartdesk.config import ZoneConfig


@dataclass
class IconPosition:
    name: str
    col: int
    row: int


def read_icon_positions(desktop_path: Path) -> list[IconPosition]:
    """Read current desktop icon grid positions. TODO: implement via win32."""
    _ = desktop_path
    return []


def apply_zone_layout(
    desktop_path: Path,
    categories: dict[str, str],
    zones: dict[str, ZoneConfig],
) -> list[IconPosition]:
    """Assign icons to zones based on category mapping. TODO: implement."""
    _ = desktop_path
    positions: list[IconPosition] = []
    zone_items: dict[str, list[str]] = {}
    for name, category in categories.items():
        zone_items.setdefault(category, []).append(name)

    for category, names in zone_items.items():
        zone = zones.get(category) or zones.get("default")
        if not zone:
            continue
        col, row = zone.origin
        for name in sorted(names):
            positions.append(IconPosition(name=name, col=col, row=row))
            col += 1
            if col >= zone.origin[0] + zone.cols:
                col = zone.origin[0]
                row += 1
            if row >= zone.origin[1] + zone.rows:
                break

    return positions


def write_icon_positions(desktop_path: Path, positions: list[IconPosition]) -> None:
    """Persist icon positions to Windows desktop. TODO: implement via win32."""
    _ = desktop_path, positions
    raise NotImplementedError(
        "Icon position write is not yet implemented. "
        "Requires Windows Shell ListView / registry integration."
    )
