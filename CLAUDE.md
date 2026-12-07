# CLAUDE.md

Workshop material (Thai) for "Infrastructure to Application — DeepSeek + Cline": a 6-hour hands-on course where
participants use the Cline VS Code extension with the DeepSeek API to read, configure and monitor a lab
MikroTik CRS (RouterOS v7) through its REST API. Docs are in Thai; code and comments are in English.

## Layout
- `docs/M0..M6-*.md` — one file per module; the agenda/timings live in `README.md`. Keep timings in sync when editing.
- `.clinerules/` — rules Cline (the participants' agent) loads. `01-safety.md` is the participant-facing guardrail contract.
- `lab/crs-baseline.rsc` — RouterOS script to prepare each group's CRS (mgmt on ether1, `cline` user in group `ai-operator`).
- `tools/` — Python CLI run from repo root (`python tools/<x>.py`); modules import each other by bare name (`from mikrotik import ...`).
  - `mikrotik.py` REST client: GET=print, PUT=add, PATCH=set, DELETE=remove, POST=command. Reads `.env`.
  - `inventory.py` read-only `collect(mt, sections)`; reused by MCP server.
  - `apply.py` guarded change engine for `changes/*.yaml` (validate → plan → risky check → backup → execute → undo journal → verify).
  - `backup.py`, `monitor.py` (`Poller` reused by `app/`).
- `mcp_server/mikrotik_mcp.py` — MCP stdio server (mcp SDK 2.x `MCPServer`); `apply_change` requires a `plan_token` from `plan_change`.
- `app/` — FastAPI + single static HTML dashboard (`uvicorn app.main:app --reload`). Read-only by design.
- `changes/` — reference solutions for M3 labs.

## Setup / checks
```
python -m venv .venv && .venv/Scripts/activate && pip install -r requirements.txt
cp .env.example .env
python -m py_compile tools/*.py mcp_server/*.py app/*.py
python tools/check.py           # needs a reachable CRS
```
There is no test suite and no device in CI; verify against a CRS or a CHR VM before changing REST call shapes.

## Rules for editing
- Never weaken guardrails (`ALLOWED_PATHS`, `RISKY_FIELDS`, `MT_MGMT_INTERFACES` protection, dry-run default,
  plan_token requirement, `print_menu` blocklist) — they are the teaching point of M3/M4.
- The dashboard and read tools must stay read-only.
- Do not commit `.env`, `backups/`, `journal/`, `data/` (already in `.gitignore`).
- RouterOS REST behaviour differs between v7 minor versions; target v7.15+ and note any version-specific call in docs.
- When changing a tool's CLI flags or file format, update the matching `docs/M*.md`, `.clinerules/02-project.md` and `prompts/README.md`.
