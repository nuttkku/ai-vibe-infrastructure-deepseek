# CLAUDE.md

Workshop material (Thai) for "Infrastructure to Application — DeepSeek + Cline": a 6-hour hands-on course where
participants use the Cline VS Code extension with the DeepSeek API to read, configure and monitor a lab
**MikroTik CHR** (Cloud Hosted Router, RouterOS v7) through its REST API. Docs are in Thai; code and comments in English.

## Runtime model (hybrid)
- All Python (tools, MCP server, dashboard) runs in Docker via `compose.yaml` — never assume a local venv.
- **Windows**: Docker Engine inside WSL2; VS Code/Cline run in Remote-WSL. CHR runs as container `chr-lab`
  (compose profile `chr`, `docker/chr/`: QEMU x86_64 + `/dev/kvm`). Tools reach it at `MT_HOST=chr`.
- **Mac**: OrbStack (or Docker Desktop) for code; CHR **arm64** runs in **UTM** (Docker on Mac has no KVM, so CHR-in-Docker
  would be software-emulated and too slow). `COMPOSE_PROFILES` empty, `MT_HOST=<UTM VM IP>`.
- CHR NICs: ether1 = management (QEMU user NAT 10.0.2.0/24 / UTM shared net), ether2..ether6 = isolated lab ports in `bridge1`.
- Host ports (Windows): 8443 REST/HTTPS, 2222 SSH, 8291 WinBox, 8000 dashboard — all bound to 127.0.0.1.

## Layout
- `docs/M0..M6-*.md` — one file per module; agenda/timings live in `README.md`. Keep them in sync.
- `.clinerules/` — rules Cline loads. `01-safety.md` is the participant-facing guardrail contract.
- `lab/chr-baseline.rsc` — pasted into the CHR terminal as one `{ }` block (so `:local` survives); sets `cline` user (group `ai-operator`), HTTPS only.
- `tools/` — Python CLI (`docker compose run --rm tools python tools/<x>.py`); modules import each other by bare name.
  - `mikrotik.py` REST client: GET=print, PUT=add, PATCH=set, DELETE=remove, POST=command. Reads `.env`.
  - `inventory.py` read-only `collect(mt, sections)`; reused by MCP server.
  - `apply.py` guarded change engine for `changes/*.yaml` (validate → plan → risky check → backup → execute → undo journal → verify).
  - `backup.py`, `monitor.py` (`Poller` reused by `app/`).
- `mcp_server/mikrotik_mcp.py` — MCP stdio server (mcp SDK 2.x `MCPServer`); Cline launches it with
  `docker compose -f <abs>/compose.yaml run --rm -T tools python mcp_server/mikrotik_mcp.py`. `apply_change` requires a `plan_token`.
- `app/` — FastAPI + single static HTML dashboard (compose service `dashboard`). Read-only by design.
- `changes/` — reference solutions for M3 labs.

## Setup / checks
```
cp .env.example .env
docker compose build
docker compose run --rm tools python -m py_compile tools/*.py mcp_server/*.py app/main.py
docker compose up -d && docker compose run --rm tools      # check.py against CHR (after baseline)
```
No test suite and no router in CI; verify REST call shapes against a CHR before changing them.

## Rules for editing
- Never weaken guardrails (`ALLOWED_PATHS`, `RISKY_FIELDS`, `MT_MGMT_INTERFACES` protection, dry-run default,
  plan_token requirement, `print_menu` blocklist) — they are the teaching point of M3/M4.
- The dashboard and read tools must stay read-only.
- Do not commit `.env`, `backups/`, `journal/`, `data/`.
- Shell scripts and Dockerfiles must stay LF (`.gitattributes`); the repo is edited on Windows.
- CHR has no health sensors, no routerboard info, and the free license caps each interface at 1 Mbps — code must tolerate empty values.
- Target RouterOS v7.15+; `CHR_VERSION` in `.env` selects the image.
- When changing a tool's CLI flags, file format or a compose service, update the matching `docs/M*.md`, `.clinerules/02-project.md` and `prompts/README.md`.
