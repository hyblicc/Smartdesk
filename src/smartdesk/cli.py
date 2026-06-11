"""SmartDesk CLI entry point."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from smartdesk.classifier import classify_items
from smartdesk.config import load_config
from smartdesk.icon_layout import apply_zone_layout, read_icon_positions, write_icon_positions
from smartdesk.organizer import organize_items
from smartdesk.reporter import OrganizeReport
from smartdesk.scanner import scan_desktop
from smartdesk.scheduler import install_windows_task
from smartdesk.undo import OrganizeSnapshot, undo_last


@click.group()
def main() -> None:
    """SmartDesk - Windows desktop auto-organizer."""


@main.command()
def organize() -> None:
    """Scan desktop, classify with LLM, move files, and arrange icons."""
    cfg = load_config()
    errors: list[str] = []

    skip = {cfg.root_folder_name}
    items = scan_desktop(cfg.desktop_path, skip_names=skip)
    if not items:
        click.echo("Desktop is empty or no items to organize.")
        return

    click.echo(f"Found {len(items)} item(s). Classifying into: {', '.join(cfg.category_names)}")
    classifications = classify_items(
        items,
        api_key=cfg.api_key,
        base_url=cfg.base_url,
        model=cfg.model,
        categories=cfg.categories,
        language=cfg.llm_language,
        batch_size=cfg.llm_batch_size,
    )

    for name, cat in classifications.items():
        click.echo(f"  {name} -> {cat}")

    icon_before = [p.__dict__ for p in read_icon_positions(cfg.desktop_path)]
    moves = organize_items(
        cfg.desktop_path,
        items,
        classifications,
        root_folder_name=cfg.root_folder_name,
        valid_categories=cfg.category_names,
    )

    icon_layout_applied = False
    try:
        positions = apply_zone_layout(cfg.desktop_path, classifications, cfg.zones)
        write_icon_positions(cfg.desktop_path, positions)
        icon_layout_applied = True
    except NotImplementedError as exc:
        errors.append(str(exc))
        click.echo(f"Warning: {exc}", err=True)

    snapshot = OrganizeSnapshot.from_records(moves, icon_positions=icon_before)
    snapshot.save(cfg.snapshot_dir)

    report = OrganizeReport.build(
        moves,
        icon_layout_applied=icon_layout_applied,
        errors=errors,
    )
    report_path = report.save(cfg.report_dir)
    click.echo(f"Organize complete. Report: {report_path}")


@main.command()
def undo() -> None:
    """Undo the last organize run."""
    cfg = load_config()
    try:
        count = undo_last(cfg.snapshot_dir)
    except FileNotFoundError as exc:
        click.echo(str(exc), err=True)
        sys.exit(1)
    click.echo(f"Restored {count} item(s).")


@main.command()
def status() -> None:
    """Show last organize report summary."""
    cfg = load_config()
    latest = cfg.report_dir / "latest.json"
    if not latest.exists():
        click.echo("No organize history found.")
        return
    with latest.open(encoding="utf-8") as f:
        data = json.load(f)
    click.echo(json.dumps(data, ensure_ascii=False, indent=2))


@main.command("install-task")
def install_task() -> None:
    """Register Windows Task Scheduler job for weekly organize."""
    cfg = load_config()
    root = Path(__file__).resolve().parents[2]
    try:
        msg = install_windows_task(cron_hint=cfg.schedule_cron, project_root=root)
    except RuntimeError as exc:
        click.echo(str(exc), err=True)
        sys.exit(1)
    click.echo(msg)


if __name__ == "__main__":
    main()
