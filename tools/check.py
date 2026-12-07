"""M1: verify connectivity to the CRS and print a one-screen summary.

    python tools/check.py
"""
from __future__ import annotations

import sys

from mikrotik import MikroTik, MikroTikError


def main() -> int:
    try:
        mt = MikroTik()
        res = mt.get("system/resource")
        rb = mt.get("system/routerboard")
        name = mt.identity()
    except KeyError as e:
        print(f"[FAIL] missing env var {e} - copy .env.example to .env and fill it in")
        return 2
    except MikroTikError as e:
        print(f"[FAIL] {e}")
        return 1

    print(f"[OK] connected to {mt.host} as '{mt.session.auth[0]}'")
    print(f"  identity : {name}")
    print(f"  model    : {rb.get('model')}  serial={rb.get('serial-number')}")
    print(f"  RouterOS : {res.get('version')}  uptime={res.get('uptime')}")
    print(f"  CPU load : {res.get('cpu-load')}%   free RAM: {int(res.get('free-memory', 0)) // 2**20} MiB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
