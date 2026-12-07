# Workshop · Infrastructure to Application — DeepSeek + Cline

**ระยะเวลา:** 6 ชั่วโมง (ไม่รวมพักกลางวัน)
**หัวข้อ:** AI Vibe Infrastructure — ใช้ AI agent (Cline ใน VS Code + DeepSeek API) ควบคุม ตั้งค่า และมอนิเตอร์ MikroTik CRS
**ผลลัพธ์ปลายทาง:** ผู้เรียนสั่งงานอุปกรณ์เครือข่ายจริงด้วยภาษาธรรมชาติอย่างปลอดภัย และต่อยอดเป็นแอปพลิเคชันมอนิเตอร์ของตัวเองได้

```
 ┌──────────────┐   prompt    ┌─────────┐   HTTPS API   ┌──────────────────┐
 │  ผู้เรียน     │ ──────────▶ │  Cline  │ ────────────▶ │ DeepSeek API     │
 │  (VS Code)   │ ◀────────── │ (agent) │ ◀──────────── │ deepseek-chat    │
 └──────────────┘   diff/ผล    └────┬────┘               └──────────────────┘
                                   │ รันสคริปต์ / เรียก MCP tool
                                   ▼
                        ┌─────────────────────┐  REST API (HTTPS)  ┌──────────────┐
                        │ tools/ + mcp_server │ ─────────────────▶ │ MikroTik CRS │
                        │ (Python, guardrail) │ ◀───────────────── │ RouterOS v7  │
                        └──────────┬──────────┘                    └──────────────┘
                                   │
                                   ▼
                        ┌─────────────────────┐
                        │ app/ (Dashboard)    │  ← Infrastructure → Application
                        └─────────────────────┘
```

## ตารางเวลา (6 ชั่วโมง)

| เวลา | Module | เนื้อหา | Lab |
|---|---|---|---|
| 0:00–0:45 | [M0 — Setup](docs/M0-setup.md) | แนวคิด Vibe Infrastructure, ติดตั้ง Cline, ตั้งค่า DeepSeek API, Plan/Act mode, `.clinerules` | Cline ตอบคำถามแรก + อ่าน repo |
| 0:45–1:30 | [M1 — Lab & CRS Baseline](docs/M1-crs-baseline.md) | Topology, เปิด REST API แบบปลอดภัย, user สิทธิ์จำกัด, `.env` | ต่อ CRS ได้ด้วย `tools/check.py` |
| 1:30–2:30 | [M2 — Read-only Vibe](docs/M2-readonly.md) | ให้ AI อ่านสถานะ: resource, health, interface, bridge/VLAN, log | สร้างรายงานสุขภาพอุปกรณ์ด้วย prompt |
| 2:30–2:45 | — | พัก | — |
| 2:45–4:00 | [M3 — Config with Guardrails](docs/M3-config-guardrails.md) | Backup → Plan → Diff → Approve → Apply → Verify → Rollback | สร้าง VLAN + access/trunk port ด้วย AI |
| 4:00–5:00 | [M4 — MCP Server](docs/M4-mcp-server.md) | สร้าง MCP server ให้ Cline เรียก tool ของ CRS โดยตรง | ต่อ `mcp_server/` เข้ากับ Cline |
| 5:00–5:45 | [M5 — Monitoring App](docs/M5-monitoring-app.md) | Poller + Dashboard + Alert (Infrastructure → Application) | Vibe-code dashboard ของตัวเอง |
| 5:45–6:00 | [M6 — Wrap-up](docs/M6-wrapup.md) | ความปลอดภัย, ค่าใช้จ่าย token, ข้อจำกัดของ AI, แนวทางใช้งานจริง | แบบประเมิน |

## โครงสร้าง repo

```
.clinerules/            กฎที่ Cline ต้องทำตามทุกครั้ง (guardrail)
docs/                   คู่มือแต่ละ module (ภาษาไทย)
lab/                    สคริปต์ RouterOS สำหรับเตรียม CRS
tools/                  Python CLI: client, check, inventory, backup, plan/apply, monitor
mcp_server/             MCP server สำหรับ Cline
app/                    Dashboard มอนิเตอร์ (FastAPI + HTML)
prompts/                ตัวอย่าง prompt ที่ใช้ในแต่ละ lab
```

## Quick start

```powershell
git clone <repo> ; cd ai-vibe-infrastructure-deepseek
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # แก้ค่า MT_HOST / MT_USER / MT_PASS
python tools/check.py       # ทดสอบการเชื่อมต่อ CRS
```

## สิ่งที่ผู้เรียนต้องเตรียม

- Notebook ที่ติดตั้ง **VS Code**, **Python 3.11+**, **Git**
- **DeepSeek API key** (https://platform.deepseek.com) เติมเครดิตขั้นต่ำ — workshop ทั้งวันใช้ราว 1–3 USD ต่อคน
- MikroTik **CRS3xx / CRS5xx (RouterOS v7.x)** 1 ตัวต่อกลุ่ม หรือ **CHR** บน VM สำหรับฝึกที่บ้าน
- สาย LAN เข้าพอร์ต management ของ CRS

## กฎเหล็กของ workshop

1. **ห้ามใช้กับอุปกรณ์ production** — ใช้เฉพาะอุปกรณ์ lab
2. **ปิด Auto-approve** สำหรับ "Execute commands" ใน Cline เสมอ
3. ทุกการเปลี่ยนแปลงต้องผ่าน `tools/apply.py` (มี backup + dry-run + confirm) — ห้ามให้ AI ยิง REST แบบเขียนเองตรง ๆ
4. ห้ามใส่ password / API key ใน prompt หรือ commit — อยู่ใน `.env` เท่านั้น
