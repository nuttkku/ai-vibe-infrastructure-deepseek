# Project context

- Everything runs in Docker (`compose.yaml`). Run tools from the repo root: `docker compose run --rm tools python tools/<name>.py`.
- Router = MikroTik CHR: Windows -> container `chr-lab` (compose profile `chr`), Mac -> UTM VM. `MT_HOST` in `.env` points to it.
- Ports: ether1 = management (never touch), ether2..ether6 = lab ports in `bridge1`. CHR has no health sensors / routerboard info.
- `tools/mikrotik.py` — REST client (`get`, `add`=PUT, `set`=PATCH, `remove`=DELETE, `cmd`=POST, `find`, `export`).
- `tools/inventory.py` — read-only report (`--json`, `--section system|health|interfaces|bridge|log`).
- `tools/backup.py` — export snapshot to `backups/`, `--diff OLD NEW`.
- `tools/apply.py` — guarded change engine (dry-run by default). Allowed menus are in `ALLOWED_PATHS`.
- `tools/monitor.py` — poller with thresholds, writes `data/metrics.csv`.
- `mcp_server/mikrotik_mcp.py` — MCP server (read tools + plan_change/apply_change).
- `app/` — FastAPI dashboard, compose service `dashboard` on http://localhost:8000.

## Bridge VLAN facts (RouterOS v7, same on CHR and CRS3xx)
- Use ONE bridge with `vlan-filtering=yes` (on CRS3xx hardware the switch chip offloads it; on CHR it is done in software).
- Access port: `/interface bridge port` `pvid=<vlan>` + listed as `untagged` in `/interface bridge vlan`.
- Trunk port: listed as `tagged` in `/interface bridge vlan`; include `bridge1` in `tagged` if the CPU needs that VLAN (e.g. a VLAN interface with an IP).
- Build the VLAN table and pvids FIRST, enable `vlan-filtering` LAST (separate change file).

## When editing code
- Keep tools/ dependency-free beyond requirements.txt (rebuild the image with `docker compose build tools` after changing it). Do not weaken guardrails in apply.py (ALLOWED_PATHS, RISKY_FIELDS, mgmt protection) unless the human explicitly asks.
