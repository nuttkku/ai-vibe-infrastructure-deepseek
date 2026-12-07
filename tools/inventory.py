"""M2: read-only inventory / health report. Safe to run anytime.

    python tools/inventory.py              # human readable
    python tools/inventory.py --json       # machine readable (for AI / app)
    python tools/inventory.py --section interfaces
"""
from __future__ import annotations

import argparse
import json
import sys

from mikrotik import MikroTik, MikroTikError


def collect(mt: MikroTik, sections: list[str]) -> dict:
    out: dict = {}
    if "system" in sections:
        r = mt.get("system/resource")
        out["system"] = {
            "identity": mt.identity(),
            "board": r.get("board-name"),
            "version": r.get("version"),
            "uptime": r.get("uptime"),
            "cpu_load_pct": int(r.get("cpu-load", 0)),
            "mem_used_pct": round(100 * (1 - int(r["free-memory"]) / int(r["total-memory"])), 1),
            "hdd_free_mib": int(r.get("free-hdd-space", 0)) // 2**20,
        }
    if "health" in sections:
        # hardware sensors (temperature, PSU, fan); CHR usually returns none
        try:
            rows = mt.get("system/health")  # list of sensors; CHR returns a status dict instead
            out["health"] = ({h["name"]: f"{h['value']}{h.get('type', '')}" for h in rows}
                             if isinstance(rows, list) else {})
        except MikroTikError:
            out["health"] = {}
    if "interfaces" in sections:
        out["interfaces"] = [
            {
                "name": i["name"],
                "type": i.get("type"),
                "running": i.get("running") == "true",
                "disabled": i.get("disabled") == "true",
                "rx_byte": int(i.get("rx-byte", 0)),
                "tx_byte": int(i.get("tx-byte", 0)),
                "link_downs": int(i.get("link-downs", 0)),
                "comment": i.get("comment", ""),
            }
            for i in mt.get("interface")
        ]
    if "bridge" in sections:
        out["bridge"] = {
            "bridges": [
                {"name": b["name"], "vlan_filtering": b.get("vlan-filtering"), "pvid": b.get("pvid")}
                for b in mt.get("interface/bridge")
            ],
            "ports": [
                {"interface": p["interface"], "bridge": p["bridge"], "pvid": p.get("pvid"),
                 "frame_types": p.get("frame-types"), "hw": p.get("hw-offload")}
                for p in mt.get("interface/bridge/port")
            ],
            "vlans": [
                {"bridge": v["bridge"], "vlan_ids": v.get("vlan-ids"),
                 "tagged": v.get("tagged", ""), "untagged": v.get("untagged", "")}
                for v in mt.get("interface/bridge/vlan")
            ],
        }
    if "log" in sections:
        logs = mt.get("log")
        out["log"] = [
            {"time": l.get("time"), "topics": l.get("topics"), "message": l.get("message")}
            for l in logs[-30:]
            if any(t in l.get("topics", "") for t in ("error", "warning", "critical", "interface", "account"))
        ]
    return out


def print_human(d: dict) -> None:
    if s := d.get("system"):
        print(f"== {s['identity']} ({s['board']}) RouterOS {s['version']} up {s['uptime']}")
        print(f"   CPU {s['cpu_load_pct']}%  RAM {s['mem_used_pct']}%  disk free {s['hdd_free_mib']} MiB")
    if h := d.get("health"):
        print("== health: " + ", ".join(f"{k}={v}" for k, v in h.items()))
    if ifs := d.get("interfaces"):
        print("== interfaces")
        for i in ifs:
            st = "DIS " if i["disabled"] else ("UP  " if i["running"] else "DOWN")
            print(f"   {st} {i['name']:<18} {i['type']:<8} downs={i['link_downs']:<4} {i['comment']}")
    if b := d.get("bridge"):
        print("== bridge")
        for br in b["bridges"]:
            print(f"   {br['name']} vlan-filtering={br['vlan_filtering']} pvid={br['pvid']}")
        for p in b["ports"]:
            print(f"   port {p['interface']:<10} pvid={p['pvid']:<5} frames={p['frame_types']} hw={p['hw']}")
        for v in b["vlans"]:
            print(f"   vlan {v['vlan_ids']:<6} tagged=[{v['tagged']}] untagged=[{v['untagged']}]")
    if logs := d.get("log"):
        print("== recent important log")
        for l in logs:
            print(f"   {l['time']} [{l['topics']}] {l['message']}")


def main() -> int:
    all_sections = ["system", "health", "interfaces", "bridge", "log"]
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--section", action="append", choices=all_sections)
    a = ap.parse_args()
    try:
        data = collect(MikroTik(), a.section or all_sections)
    except MikroTikError as e:
        print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    if a.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print_human(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
