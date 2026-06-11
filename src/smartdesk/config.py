"""Configuration loading for SmartDesk."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

from smartdesk.categories import DEFAULT_CATEGORIES


@dataclass
class ZoneConfig:
    origin: tuple[int, int]
    cols: int
    rows: int


@dataclass
class AppConfig:
    desktop_path: Path
    api_key: str
    base_url: str
    model: str
    schedule_cron: str
    schedule_enabled: bool
    llm_batch_size: int
    llm_language: str
    root_folder_name: str
    categories: dict[str, str]
    zones: dict[str, ZoneConfig] = field(default_factory=dict)
    snapshot_dir: Path = Path("data/snapshots")
    report_dir: Path = Path("logs/reports")

    @property
    def category_names(self) -> list[str]:
        return list(self.categories.keys())


def _default_desktop() -> Path:
    return Path(os.environ.get("USERPROFILE", "")) / "Desktop"


def load_config(config_path: Path | None = None) -> AppConfig:
    load_dotenv()

    root = Path(__file__).resolve().parents[2]
    cfg_file = config_path or root / "config" / "config.yaml"
    if not cfg_file.exists():
        cfg_file = root / "config" / "config.example.yaml"

    raw: dict[str, Any] = {}
    if cfg_file.exists():
        with cfg_file.open(encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}

    desktop = raw.get("desktop", {})
    schedule = raw.get("schedule", {})
    llm = raw.get("llm", {})
    paths = raw.get("paths", {})
    organize = raw.get("organize", {})
    zones_raw = raw.get("zones", {})

    zones: dict[str, ZoneConfig] = {}
    for name, z in zones_raw.items():
        if name == "default" or not isinstance(z, dict):
            continue
        origin = z.get("origin", [0, 0])
        zones[name] = ZoneConfig(
            origin=(int(origin[0]), int(origin[1])),
            cols=int(z.get("cols", 4)),
            rows=int(z.get("rows", 12)),
        )

    categories_raw = organize.get("categories", DEFAULT_CATEGORIES)
    categories = {str(k): str(v) for k, v in categories_raw.items()}

    desktop_path = desktop.get("path") or str(_default_desktop())

    return AppConfig(
        desktop_path=Path(desktop_path),
        api_key=os.getenv("API_KEY", ""),
        base_url=os.getenv("BASE_URL", "https://api.openai.com/v1"),
        model=os.getenv("MODEL", "gpt-4o-mini"),
        schedule_cron=schedule.get("cron", "0 22 * * 0"),
        schedule_enabled=bool(schedule.get("enabled", True)),
        llm_batch_size=int(llm.get("batch_size", 50)),
        llm_language=llm.get("language", "zh"),
        root_folder_name=organize.get("root_folder", "SmartDesk"),
        categories=categories,
        zones=zones,
        snapshot_dir=root / paths.get("snapshot_dir", "data/snapshots"),
        report_dir=root / paths.get("report_dir", "logs/reports"),
    )
