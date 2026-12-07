# M4 — MCP Server: ให้ Cline คุย CRS ด้วย tool โดยตรง (60 นาที)

## ทำไมต้อง MCP
ใน M2–M3 Cline ต้อง "รันคำสั่ง shell แล้วอ่านข้อความ" — ใช้ token มากและควบคุมยาก
**MCP (Model Context Protocol)** ให้เรานิยาม *tool* ที่มีชื่อ, คำอธิบาย, พารามิเตอร์ชัดเจน → AI เรียกได้ตรง และเรากำหนดได้ว่า tool ไหน auto-approve

```
Cline ──stdio──▶ mcp_server/mikrotik_mcp.py ──▶ tools/apply.py (guardrails) ──REST──▶ CRS
```

| Tool | ประเภท | auto-approve? |
|---|---|---|
| `get_system`, `get_interfaces`, `get_bridge_vlans`, `get_log` | read | ได้ |
| `print_menu(path)` | read (บล็อกเมนูที่มีความลับ) | ไม่แนะนำ |
| `plan_change(change_yaml)` | dry-run, คืน `plan_token` | ไม่ |
| `apply_change(plan_token, acknowledge_risky)` | เขียนจริง | **ห้าม** |

`apply_change` รับได้เฉพาะ `plan_token` จาก `plan_change` → AI ข้ามขั้น dry-run ไม่ได้

## 1. ลงทะเบียนใน Cline (15 นาที)

Cline → ไอคอน **MCP Servers** → Installed → **Configure MCP Servers** → แก้ `cline_mcp_settings.json`:

```json
{
  "mcpServers": {
    "mikrotik": {
      "command": "C:/path/to/ai-vibe-infrastructure-deepseek/.venv/Scripts/python.exe",
      "args": ["C:/path/to/ai-vibe-infrastructure-deepseek/mcp_server/mikrotik_mcp.py"],
      "disabled": false,
      "autoApprove": ["get_system", "get_interfaces", "get_bridge_vlans", "get_log"]
    }
  }
}
```
(macOS/Linux: `.venv/bin/python`)

ต้องเห็น `mikrotik` สถานะเขียว และรายการ tool 7 ตัว

## 2. Lab 4.1 — ถามแบบธรรมชาติ (10 นาที)

```
ตอนนี้อุณหภูมิ CRS เท่าไหร่ และพอร์ตไหนบ้างที่ running อยู่
```
สังเกต: Cline เรียก `get_system` / `get_interfaces` ตรง ๆ ไม่ต้องรัน shell → เร็วและถูกกว่า

## 3. Lab 4.2 — เปลี่ยน config ผ่าน MCP (15 นาที)

```
ย้าย ether6 ไป VLAN 10 แบบ access port ใช้ plan_change ก่อน แล้วรอฉันอนุมัติ
```
- Cline จะเรียก `plan_change` → แสดง plan
- พิมพ์ "อนุมัติ" → Cline เรียก `apply_change` → กด Approve ใน UI อีกชั้น
- ผลลัพธ์มีคำสั่ง undo ให้

## 4. Lab 4.3 — Vibe-code tool ใหม่ (20 นาที)

```
เพิ่ม MCP tool ชื่อ get_port_traffic(interface) ใน mcp_server/mikrotik_mcp.py
ที่เรียก POST interface/monitor-traffic ด้วย {"interface": <name>, "once": ""}
คืน rx/tx bits-per-second ห้ามเพิ่ม tool ที่เขียน config
```
แล้ว Restart server ในหน้า MCP Servers และทดสอบ: "ether2 ตอนนี้วิ่งกี่ Mbps"

## คำถามชวนคิด
- ทำไม `print_menu` ต้องบล็อก `user`, `ppp/secret`, `certificate`?
- ถ้าแชร์ MCP server นี้ให้ทั้งทีม ควรย้าย credential และ audit log ไปไว้ที่ไหน?
