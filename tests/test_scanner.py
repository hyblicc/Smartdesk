import tempfile
from pathlib import Path

from smartdesk.scanner import scan_desktop


def test_skip_root_folder():
    with tempfile.TemporaryDirectory() as tmp:
        desktop = Path(tmp)
        (desktop / "note.txt").write_text("")
        (desktop / "SmartDesk").mkdir()

        items = scan_desktop(desktop, skip_names={"SmartDesk"})
        assert len(items) == 1
        assert items[0].name == "note.txt"
