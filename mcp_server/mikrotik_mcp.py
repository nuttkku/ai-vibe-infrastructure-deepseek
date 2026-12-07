"""M4: MCP server (mcp Python SDK 2.x MCPServer) exposing the CHR to Cline as tools.

Read-only tools run freely. Change tools reuse tools/apply.py, so the same
guardrails apply, and 'apply_change' only works with a plan_token returned by
'plan_change' for the exact same YAML (the human must approve both calls in Cline).

Register in Cline -> MCP Servers -> Configure (cline_mcp_settings.json):
    "mikrotik": {
      "command": "<repo>/.venv/Scripts/python.exe",
      "args": ["<repo>/mcp_server/mikrotik_mcp.py"],
      "disabled": false,
      "autoApprove": ["get_system", "get_interfaces", "get_bridge_vlans", "get_log"]
    }
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import yaml  # noqa: E402
from mcp.server.mcpserver import MCPServer  # noqa: E402  (mcp SDK 2.x)

import apply as engine  # noqa: E402
from backup import snapshot  # noqa: E402
from inventory import collect  # noqa: E402
from mikrotik import ROOT, MikroTik  # noqa: E402

mcp = MCPServer("mikrotik-chr")
_mt: MikroTik | None = None
_pending: dict[str, str] = {}  # plan_token -> yaml text


def mt() -> MikroTik:
    global _mt
    if _mt is None:
        _mt = MikroTik()
    return _mt


# ---------------- read-only ----------------
@mcp.tool()
def get_system() -> dict:
    """Identity, model, RouterOS version, uptime, CPU/RAM and health sensors (temperature, PSU, fan)."""
    return collect(mt(), ["system", "health"])


@mcp.tool()
def get_interfaces() -> list[dict]:
    """All interfaces with running/disabled state, byte counters, link-down count and comment."""
    return collect(mt(), ["interfaces"])["interfaces"]


@mcp.tool()
def get_bridge_vlans() -> dict:
    """Bridges (vlan-filtering), bridge ports (pvid, frame-types, hw-offload) and the bridge VLAN table."""
    return collect(mt(), ["bridge"])["bridge"]


@mcp.tool()
def get_log() -> list[dict]:
    """Recent important log lines (error, warning, critical, interface, account topics)."""
    return collect(mt(), ["log"])["log"]


@mcp.tool()
def print_menu(path: str) -> list[dict]:
    """Generic read-only print of any RouterOS menu, e.g. 'ip/address', 'interface/ethernet'.
    Secrets-bearing menus are blocked."""
    blocked = ("user", "ppp/secret", "certificate", "ip/ipsec", "system/script", "interface/wireguard")
    p = path.strip("/")
    if p.startswith(blocked):
        raise ValueError(f"menu '{p}' is blocked for AI access")
    return mt().get(p)


# ---------------- changes (guarded) ----------------
@mcp.tool()
def plan_change(change_yaml: str) -> dict:
    """Dry-run a change written in the tools/apply.py YAML format (description + changes[]).
    Returns the plan, risky warnings and a plan_token required by apply_change.
    Allowed paths: interface/bridge, interface/bridge/port, interface/bridge/vlan, interface/vlan,
    interface/ethernet, interface/list/member, ip/address, ip/pool, ip/dhcp-server,
    ip/dhcp-server/network, system/identity, snmp/community (see ALLOWED_PATHS in tools/apply.py)."""
    spec = yaml.safe_load(change_yaml)
    changes = engine.validate(spec)
    actions = engine.plan(mt(), changes)
    buf = io.StringIO()
    with redirect_stdout(buf):
        engine.show(actions)
    token = hashlib.sha256(change_yaml.encode()).hexdigest()[:12]
    _pending[token] = change_yaml
    return {"plan": buf.getvalue(), "risky": engine.risky(actions), "plan_token": token,
            "next": "Show this plan to the human. Call apply_change only after they approve."}


@mcp.tool()
def apply_change(plan_token: str, acknowledge_risky: bool = False) -> dict:
    """Apply a change previously returned by plan_change. Takes a backup first, writes an
    undo journal, verifies the result. Risky changes need acknowledge_risky=true AND the human's OK."""
    if plan_token not in _pending:
        raise ValueError("unknown plan_token - call plan_change first")
    spec = yaml.safe_load(_pending[plan_token])
    changes = engine.validate(spec)
    actions = [a for a in engine.plan(mt(), changes) if a["op"] != "noop"]
    if not actions:
        return {"result": "nothing to do"}
    if engine.risky(actions) and not acknowledge_risky:
        raise ValueError("plan contains risky changes; human must approve and pass acknowledge_risky=true")
    buf = io.StringIO()
    with redirect_stdout(buf):
        bk = snapshot(mt(), "pre-mcp")
        undo = engine.execute(mt(), actions)
        engine.JOURNAL_DIR.mkdir(exist_ok=True)
        jp = engine.JOURNAL_DIR / f"mcp-{plan_token}.json"
        jp.write_text(json.dumps({"backup": str(bk), "undo": undo}, indent=2), "utf-8")
        ok = engine.verify(mt(), changes)
    del _pending[plan_token]
    return {"log": buf.getvalue(), "verified": ok, "backup": str(bk.relative_to(ROOT)),
            "undo": f"docker compose run --rm tools python tools/apply.py --undo {jp.relative_to(ROOT)} --yes"}


if __name__ == "__main__":
    mcp.run()  # stdio transport
