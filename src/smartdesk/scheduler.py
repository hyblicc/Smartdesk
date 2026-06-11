"""Scheduling: daemon loop and Windows Task Scheduler registration."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def install_windows_task(*, cron_hint: str, project_root: Path) -> str:
    """Register a weekly task via schtasks. cron_hint used for documentation only."""
    python = sys.executable
    cli = f'"{python}" -m smartdesk.cli organize'
    task_name = "SmartDeskWeeklyOrganize"
    # Weekly Sunday 22:00
    cmd = [
        "schtasks",
        "/Create",
        "/TN",
        task_name,
        "/TR",
        cli,
        "/SC",
        "WEEKLY",
        "/D",
        "SUN",
        "/ST",
        "22:00",
        "/F",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=project_root)
    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)
    return f"Task '{task_name}' installed. Schedule: weekly Sunday 22:00 ({cron_hint})"
