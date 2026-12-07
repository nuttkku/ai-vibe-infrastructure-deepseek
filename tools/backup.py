"""M3: snapshot the running config to backups/<identity>-<timestamp>.rsc (local) and
create a binary backup on the device. Run before every change.

    python tools/backup.py
    python tools/backup.py --diff backups/a.rsc backups/b.rsc
"""
from __future__ import annotations

import argparse
import difflib
import sys
from datetime import datetime
from pathlib import Path

from mikrotik import ROOT, MikroTik, MikroTikError

BACKUP_DIR = ROOT / "backups"


def snapshot(mt: MikroTik, tag: str = "") -> Path:
    BACKUP_DIR.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    name = f"{mt.identity()}-{ts}{'-' + tag if tag else ''}"
    path = BACKUP_DIR / f"{name}.rsc"
    path.write_text(mt.export(), encoding="utf-8")
    # binary backup stays on the device's flash: /file -> <name>.backup
    mt.cmd("system/backup/save", {"name": name, "dont-encrypt": "yes"})
    return path


def diff(a: Path, b: Path) -> str:
    strip = lambda t: [l for l in t.splitlines() if not l.startswith("#")]  # drop timestamp header
    return "\n".join(
        difflib.unified_diff(strip(a.read_text("utf-8")), strip(b.read_text("utf-8")),
                             str(a.name), str(b.name), lineterm="")
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="")
    ap.add_argument("--diff", nargs=2, type=Path, metavar=("OLD", "NEW"))
    a = ap.parse_args()
    if a.diff:
        print(diff(*a.diff) or "(no difference)")
        return 0
    try:
        p = snapshot(MikroTik(), a.tag)
    except MikroTikError as e:
        print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    print(f"[OK] export saved: {p.relative_to(ROOT)} (binary .backup saved on device)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
