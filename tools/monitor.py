"""M5: poll the CHR every N seconds, compute per-interface throughput, check thresholds,
append to data/metrics.csv and print alerts.

    python tools/monitor.py                 # every 10 s
    python tools/monitor.py --interval 5 --once
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from datetime import datetime

from mikrotik import ROOT, MikroTik, MikroTikError

DATA = ROOT / "data" / "metrics.csv"
THRESH = {
    "cpu": float(os.getenv("ALERT_CPU_PCT", 80)),
    "temp": float(os.getenv("ALERT_TEMP_C", 70)),
    "util": float(os.getenv("ALERT_PORT_UTIL_PCT", 80)),
}
SPEED_BPS = {"10M": 1e7, "100M": 1e8, "1G": 1e9, "2.5G": 2.5e9, "10G": 1e10, "25G": 2.5e10, "40G": 4e10, "100G": 1e11}


def link_speed(rate: str | None) -> float | None:
    if not rate:
        return None
    for k, v in SPEED_BPS.items():
        if rate.startswith(k):
            return v
    return None


class Poller:
    def __init__(self, mt: MikroTik) -> None:
        self.mt = mt
        self.prev: dict[str, tuple[float, int, int]] = {}
        self.was_running: dict[str, bool] = {}
        self.rates: dict[str, str] = {}

    def refresh_rates(self) -> None:
        """Negotiated link rate of each ethernet port (for utilisation %)."""
        for e in self.mt.get("interface/ethernet"):
            try:
                m = self.mt.cmd("interface/ethernet/monitor", {"numbers": e["name"], "once": ""})
                self.rates[e["name"]] = (m[0] if isinstance(m, list) else m).get("rate", "")
            except MikroTikError:
                pass

    def sample(self) -> dict:
        now = time.time()
        res = self.mt.get("system/resource")
        health = {}
        try:
            rows = self.mt.get("system/health")  # list of sensors; CHR returns a status dict instead
            health = {h["name"]: h["value"] for h in rows} if isinstance(rows, list) else {}
        except MikroTikError:
            pass
        temp = next((float(v) for k, v in health.items() if "temperature" in k), None)
        snap = {"ts": datetime.now().isoformat(timespec="seconds"),
                "cpu": int(res.get("cpu-load", 0)), "temp": temp, "ports": [], "alerts": []}

        for i in self.mt.get("interface"):
            if i.get("type") != "ether":
                continue
            name, rx, tx = i["name"], int(i.get("rx-byte", 0)), int(i.get("tx-byte", 0))
            running = i.get("running") == "true"
            rx_bps = tx_bps = 0.0
            if name in self.prev:
                t0, rx0, tx0 = self.prev[name]
                dt = max(now - t0, 1e-3)
                rx_bps, tx_bps = max(rx - rx0, 0) * 8 / dt, max(tx - tx0, 0) * 8 / dt
            self.prev[name] = (now, rx, tx)
            speed = link_speed(self.rates.get(name))
            util = round(100 * max(rx_bps, tx_bps) / speed, 1) if speed and running else None
            snap["ports"].append({"name": name, "running": running, "rx_bps": round(rx_bps),
                                  "tx_bps": round(tx_bps), "util": util, "rate": self.rates.get(name, "")})
            if self.was_running.get(name) and not running:
                kind = "PORT DISABLED" if i.get("disabled") == "true" else "LINK DOWN"
                snap["alerts"].append(f"{kind} {name}")
            if self.was_running.get(name) is False and running:
                snap["alerts"].append(f"link up {name}")
            if util is not None and util >= THRESH["util"]:
                snap["alerts"].append(f"HIGH UTIL {name} {util}%")
            self.was_running[name] = running

        if snap["cpu"] >= THRESH["cpu"]:
            snap["alerts"].append(f"HIGH CPU {snap['cpu']}%")
        if temp is not None and temp >= THRESH["temp"]:
            snap["alerts"].append(f"HIGH TEMP {temp}C")
        return snap


def append_csv(s: dict) -> None:
    DATA.parent.mkdir(exist_ok=True)
    new = not DATA.exists()
    with DATA.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["ts", "cpu", "temp", "port", "running", "rx_bps", "tx_bps", "util"])
        for p in s["ports"]:
            w.writerow([s["ts"], s["cpu"], s["temp"], p["name"], p["running"], p["rx_bps"], p["tx_bps"], p["util"]])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--interval", type=float, default=10)
    ap.add_argument("--once", action="store_true")
    a = ap.parse_args()
    poller = Poller(MikroTik())
    try:
        poller.refresh_rates()
        poller.sample()  # prime counters
        while True:
            time.sleep(a.interval)
            s = poller.sample()
            append_csv(s)
            busy = sorted(s["ports"], key=lambda p: -(p["rx_bps"] + p["tx_bps"]))[:3]
            top = "  ".join(f"{p['name']} {p['rx_bps']/1e6:.1f}/{p['tx_bps']/1e6:.1f}Mbps" for p in busy)
            print(f"{s['ts']} cpu={s['cpu']}% temp={s['temp']}  {top}")
            for al in s["alerts"]:
                print(f"  ALERT: {al}")
            if a.once:
                return 0
    except MikroTikError as e:
        print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
