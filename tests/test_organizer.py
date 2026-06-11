import tempfile
from pathlib import Path

from smartdesk.organizer import organize_items
from smartdesk.scanner import DesktopItem, scan_desktop


def test_organize_into_root_folder():
    with tempfile.TemporaryDirectory() as tmp:
        desktop = Path(tmp)
        (desktop / "VS Code.lnk").write_text("")
        (desktop / "report.pdf").write_text("pdf")
        (desktop / "SmartDesk").mkdir()

        items = scan_desktop(desktop, skip_names={"SmartDesk"})
        assert len(items) == 2

        classifications = {"VS Code.lnk": "工具", "report.pdf": "文件"}
        records = organize_items(
            desktop,
            items,
            classifications,
            root_folder_name="SmartDesk",
            valid_categories=["工具", "游戏", "文件", "其他"],
        )

        assert (desktop / "SmartDesk" / "工具" / "VS Code.lnk").exists()
        assert (desktop / "SmartDesk" / "文件" / "report.pdf").exists()
        assert len(records) == 2


def test_organize_renames_on_conflict():
    with tempfile.TemporaryDirectory() as tmp:
        desktop = Path(tmp)
        (desktop / "a.txt").write_text("1")
        (desktop / "SmartDesk" / "文件").mkdir(parents=True)
        (desktop / "SmartDesk" / "文件" / "a.txt").write_text("old")

        item = DesktopItem(name="a.txt", path=desktop / "a.txt", is_dir=False, is_shortcut=False)
        records = organize_items(
            desktop,
            [item],
            {"a.txt": "文件"},
            root_folder_name="SmartDesk",
            valid_categories=["工具", "游戏", "文件", "其他"],
        )

        assert records[0].renamed is True
        assert records[0].destination.name == "a(1).txt"
