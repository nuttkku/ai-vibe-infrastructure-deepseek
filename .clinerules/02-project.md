# Project context

- Python 3.11+, virtualenv in `.venv`. Run tools from the repo root: `python tools/<name>.py`.
- `tools/mikrotik.py` — REST client (`get`, `add`=PUT, `set`=PATCH, `remove`=DELETE, `cmd`=POST, `find`, `export`).
- `tools/inventory.py` — read-only report (`--json`, `--section system|health|interfaces|bridge|log`).
- `tools/backup.py` — export snapshot to `backups/`, `--diff OLD NEW`.
- `tools/apply.py` — guarded change engine (dry-run by default). Allowed menus are in `ALLOWED_PATHS`.
- `tools/monitor.py` — poller with thresholds, writes `data/metrics.csv`.
- `mcp_server/mikrotik_mcp.py` — MCP server (read tools + plan_change/apply_change).
- `app/` — FastAPI dashboard (`uvicorn app.main:app --reload`).

## CRS3xx VLAN facts (RouterOS v7)
- Use ONE bridge with `vlan-filtering=yes`; the switch chip offloads it (`hw-offload=yes` on ports).
- Access port: `/interface bridge port` `pvid=<vlan>` + listed as `untagged` in `/interface bridge vlan`.
- Trunk port: listed as `tagged` in `/interface bridge vlan`; include `bridge1` in `tagged` if the CPU needs that VLAN (e.g. a VLAN interface with an IP).
- Build the VLAN table and pvids FIRST, enable `vlan-filtering` LAST (separate change file).

## When editing code
- Keep tools/ dependency-free beyond requirements.txt. Do not weaken guardrails in apply.py (ALLOWED_PATHS, RISKY_FIELDS, mgmt protection) unless the human explicitly asks.
