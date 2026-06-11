"""Snapshot and undo for last organize run."""

from __future__ import annotations

import json
import shutil
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from smartdesk.organizer import MoveRecord


@dataclass
class OrganizeSnapshot:
    timestamp: str
    moves: list[dict]
    icon_positions: list[dict]

    @classmethod
    def from_records(
        cls,
        moves: list[MoveRecord],
        icon_positions: list[dict] | None = None,
    ) -> OrganizeSnapshot:
        return cls(
            timestamp=datetime.now(timezone.utc).isoformat(),
            moves=[
                {
                    "source": str(r.source),
                    "destination": str(r.destination),
                    "category": r.category,
                    "renamed": r.renamed,
                }
                for r in moves
            ],
            icon_positions=icon_positions or [],
        )

    def save(self, snapshot_dir: Path) -> Path:
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        path = snapshot_dir / "last_run.json"
        with path.open("w", encoding="utf-8") as f:
            json.dump(asdict(self), f, ensure_ascii=False, indent=2)
        return path

    @classmethod
    def load(cls, snapshot_dir: Path) -> OrganizeSnapshot | None:
        path = snapshot_dir / "last_run.json"
        if not path.exists():
            return None
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        return cls(**data)


def undo_last(snapshot_dir: Path) -> int:
    snapshot = OrganizeSnapshot.load(snapshot_dir)
    if not snapshot:
        raise FileNotFoundError("No snapshot found for undo.")

    restored = 0
    for move in reversed(snapshot.moves):
        src = Path(move["destination"])
        dst = Path(move["source"])
        if not src.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        restored += 1

    # TODO: restore icon positions from snapshot.icon_positions
    return restored
