"""M3: the ONLY way configuration changes reach the CRS in this workshop.

AI (Cline) writes a declarative change file in changes/*.yaml; this tool
  1. validates it against guardrails (path allowlist, protected mgmt port, risky ops)
  2. compares it with live state and prints a plan (what will be added/changed/removed)
  3. with --yes: takes a backup, applies, verifies, and writes an undo journal
  4. with --undo <journal>: reverts the changes recorded in that journal

    python tools/apply.py changes/10-vlan20.yaml            # dry run (plan only)
    python tools/apply.py changes/10-vlan20.yaml --yes      # apply
    python tools/apply.py --undo journal/<file>.json --yes  # rollback

Change file format:
    description: Add VLAN 20 for lab users
    changes:
      - path: interface/bridge/vlan
        match: {bridge: bridge1, vlan-ids: "20"}      # identifies ONE item
        set:   {tagged: "bridge1,ether2", untagged: "ether5"}
      - path: interface/bridge/port
        match: {interface: ether5}
        set:   {pvid: "20"}
      - path: interface/vlan
        match: {name: vlan99}
        ensure: absent                                 # remove if it exists
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import yaml

from backup import snapshot
from mikrotik import ROOT, MikroTik, MikroTikError

JOURNAL_DIR = ROOT / "journal"

# Only these menus may be changed by AI-generated plans.
ALLOWED_PATHS = {
    "interface/bridge",
    "interface/bridge/port",
    "interface/bridge/vlan",
    "interface/vlan",
    "interface/ethernet",
    "interface/list/member",
    "ip/address",
    "ip/pool",
    "ip/dhcp-server",
    "ip/dhcp-server/network",
    "system/identity",
    "snmp/community",
}
# Fields whose change can cut you off from the device -> need --i-have-console
RISKY_FIELDS = {"vlan-filtering", "frame-types", "disabled", "ingress-filtering"}
# Read-only / runtime fields we must not send back when re-creating an item
READONLY_FIELDS = {"dynamic", "running", "invalid", "inactive", "actual-mtu", "mac-address",
                   "hw-offload", "status", "debug-info", "port-number", "role", "edge-port",
                   "point-to-point-port", "external-fdb", "hw", "current-tagged", "current-untagged"}


class PlanError(ValueError):
    pass


def mgmt_ports() -> set[str]:
    return {p.strip() for p in os.getenv("MT_MGMT_INTERFACES", "ether1").split(",") if p.strip()}


def validate(spec: dict) -> list[dict]:
    if not isinstance(spec, dict) or not isinstance(spec.get("changes"), list) or not spec["changes"]:
        raise PlanError("file must contain 'description' and a non-empty 'changes' list")
    protected = mgmt_ports()
    for n, c in enumerate(spec["changes"], 1):
        path = str(c.get("path", "")).strip("/")
        if path not in ALLOWED_PATHS:
            raise PlanError(f"change #{n}: path '{path}' is not in ALLOWED_PATHS")
        if not isinstance(c.get("match"), dict) or not c["match"]:
            raise PlanError(f"change #{n}: 'match' is required")
        if c.get("ensure", "present") not in ("present", "absent"):
            raise PlanError(f"change #{n}: ensure must be present|absent")
        c["path"] = path
        c["match"] = {k: str(v) for k, v in c["match"].items()}
        c["set"] = {k: str(v) for k, v in (c.get("set") or {}).items()}
        touched = {c["match"].get("interface"), c["match"].get("name")} & protected
        if touched and path in {"interface/bridge/port", "interface/ethernet", "interface/vlan", "ip/address"}:
            raise PlanError(f"change #{n}: '{touched.pop()}' is a protected management interface")
    return spec["changes"]


def plan(mt: MikroTik, changes: list[dict]) -> list[dict]:
    """Return a list of concrete actions: add / set / remove / noop."""
    actions = []
    for c in changes:
        found = mt.find(c["path"], **c["match"])
        if len(found) > 1:
            raise PlanError(f"{c['path']} {c['match']} matches {len(found)} items - make match more specific")
        cur = found[0] if found else None
        if c.get("ensure") == "absent":
            actions.append({"op": "remove" if cur else "noop", "path": c["path"], "match": c["match"], "before": cur})
            continue
        if cur is None:
            actions.append({"op": "add", "path": c["path"], "match": c["match"], "body": {**c["match"], **c["set"]}})
            continue
        delta = {k: v for k, v in c["set"].items() if str(cur.get(k)) != v}
        actions.append({"op": "set" if delta else "noop", "path": c["path"], "match": c["match"],
                        "id": cur[".id"], "body": delta, "before": {k: cur.get(k) for k in delta}})
    return actions


def risky(actions: list[dict]) -> list[str]:
    msgs = []
    for a in actions:
        hit = set(a.get("body", {})) & RISKY_FIELDS
        if hit:
            msgs.append(f"{a['path']} {a['match']}: changes {sorted(hit)}")
        if a["op"] == "remove" and a["path"] in {"interface/bridge", "ip/address"}:
            msgs.append(f"{a['path']} {a['match']}: removal")
    return msgs


def show(actions: list[dict]) -> None:
    sym = {"add": "+", "set": "~", "remove": "-", "noop": "="}
    for a in actions:
        line = f"  {sym[a['op']]} {a['op']:<6} {a['path']:<24} {a['match']}"
        if a["op"] == "set":
            line += "  " + ", ".join(f"{k}: {a['before'].get(k)!r} -> {v!r}" for k, v in a["body"].items())
        elif a["op"] == "add":
            line += f"  {a['body']}"
        print(line)


def execute(mt: MikroTik, actions: list[dict]) -> list[dict]:
    """Apply actions, returning the undo journal (in reverse order)."""
    undo: list[dict] = []
    for a in actions:
        if a["op"] == "add":
            res = mt.add(a["path"], a["body"])
            new_id = res.get(".id") if isinstance(res, dict) else None
            undo.append({"op": "remove", "path": a["path"], "id": new_id, "match": a["match"]})
        elif a["op"] == "set":
            mt.set(a["path"], a["id"], a["body"])
            undo.append({"op": "set", "path": a["path"], "id": a["id"],
                         "body": {k: ("" if v is None else v) for k, v in a["before"].items()}})
        elif a["op"] == "remove":
            mt.remove(a["path"], a["before"][".id"])
            body = {k: v for k, v in a["before"].items() if not k.startswith(".") and k not in READONLY_FIELDS}
            undo.append({"op": "add", "path": a["path"], "body": body})
        print(f"  done: {a['op']} {a['path']} {a['match']}")
    return list(reversed(undo))


def verify(mt: MikroTik, changes: list[dict]) -> bool:
    ok = True
    for c in changes:
        cur = mt.find_one(c["path"], **c["match"])
        if c.get("ensure") == "absent":
            good = cur is None
        else:
            good = cur is not None and all(str(cur.get(k)) == v for k, v in c["set"].items())
        print(f"  {'PASS' if good else 'FAIL'} {c['path']} {c['match']}")
        ok &= good
    return ok


def run_undo(mt: MikroTik, journal: Path) -> None:
    for u in json.loads(journal.read_text("utf-8"))["undo"]:
        if u["op"] == "remove":
            item_id = u.get("id") or (mt.find_one(u["path"], **u["match"]) or {}).get(".id")
            if item_id:
                mt.remove(u["path"], item_id)
        elif u["op"] == "set":
            mt.set(u["path"], u["id"], u["body"])
        elif u["op"] == "add":
            mt.add(u["path"], u["body"])
        print(f"  undone: {u['op']} {u['path']}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", type=Path)
    ap.add_argument("--yes", action="store_true", help="actually apply (default: dry run)")
    ap.add_argument("--i-have-console", action="store_true",
                    help="acknowledge risky changes (you have serial/MAC-WinBox access to recover)")
    ap.add_argument("--undo", type=Path, help="journal file to roll back")
    a = ap.parse_args()

    mt = MikroTik()
    try:
        if a.undo:
            if not a.yes:
                print(json.dumps(json.loads(a.undo.read_text("utf-8"))["undo"], indent=2))
                print("\n(dry run) add --yes to roll back")
                return 0
            snapshot(mt, "pre-undo")
            run_undo(mt, a.undo)
            return 0
        if not a.file:
            ap.error("give a change file or --undo")

        spec = yaml.safe_load(a.file.read_text("utf-8"))
        changes = validate(spec)
        actions = plan(mt, changes)
        print(f"Plan: {spec.get('description', a.file.name)}  (device: {mt.identity()})")
        show(actions)
        todo = [x for x in actions if x["op"] != "noop"]
        if not todo:
            print("Nothing to do - device already matches.")
            return 0
        warn = risky(todo)
        for w in warn:
            print(f"  ! RISKY: {w}")
        if not a.yes:
            print("\n(dry run) review the plan, then re-run with --yes")
            return 0
        if warn and not a.i_have_console:
            print("\nRefusing: risky changes need --i-have-console (make sure you can recover via MAC-WinBox/serial)")
            return 3

        bk = snapshot(mt, "pre-" + a.file.stem)
        print(f"backup: {bk.relative_to(ROOT)}")
        undo = execute(mt, todo)
        JOURNAL_DIR.mkdir(exist_ok=True)
        jp = JOURNAL_DIR / f"{datetime.now():%Y%m%d-%H%M%S}-{a.file.stem}.json"
        jp.write_text(json.dumps({"file": str(a.file), "backup": str(bk), "undo": undo}, indent=2), "utf-8")
        print(f"undo journal: {jp.relative_to(ROOT)}")
        print("verify:")
        if not verify(mt, changes):
            print(f"VERIFY FAILED - consider: python tools/apply.py --undo {jp.relative_to(ROOT)} --yes")
            return 4
        return 0
    except (PlanError, MikroTikError) as e:
        print(f"[FAIL] {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
