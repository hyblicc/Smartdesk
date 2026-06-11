"""JSON report generation."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from smartdesk.organizer import MoveRecord


@dataclass
class OrganizeReport:
    timestamp: str
    total_items: int
    categories: dict[str, int]
    moves: list[dict]
    icon_layout_applied: bool
    errors: list[str]

    @classmethod
    def build(
        cls,
        moves: list[MoveRecord],
        *,
        icon_layout_applied: bool = False,
        errors: list[str] | None = None,
    ) -> OrganizeReport:
        categories: dict[str, int] = {}
        for m in moves:
            categories[m.category] = categories.get(m.category, 0) + 1
        return cls(
            timestamp=datetime.now(timezone.utc).isoformat(),
            total_items=len(moves),
            categories=categories,
            moves=[asdict(m) for m in moves],
            icon_layout_applied=icon_layout_applied,
            errors=errors or [],
        )

    def save(self, report_dir: Path) -> Path:
        report_dir.mkdir(parents=True, exist_ok=True)
        filename = f"report_{self.timestamp.replace(':', '-').replace('+', '_')}.json"
        path = report_dir / filename
        with path.open("w", encoding="utf-8") as f:
            json.dump(asdict(self), f, ensure_ascii=False, indent=2, default=str)
        latest = report_dir / "latest.json"
        with latest.open("w", encoding="utf-8") as f:
            json.dump(asdict(self), f, ensure_ascii=False, indent=2, default=str)
        return path
