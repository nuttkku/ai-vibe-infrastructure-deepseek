# Workshop · Infrastructure to Application — DeepSeek + Cline

**ระยะเวลา:** 6 ชั่วโมง (ไม่รวมพักกลางวัน)
**หัวข้อ:** AI Vibe Infrastructure — ใช้ AI agent (Cline ใน VS Code + DeepSeek API) ควบคุม ตั้งค่า และมอนิเตอร์ **MikroTik CHR** (Cloud Hosted Router, RouterOS v7)
**ผลลัพธ์ปลายทาง:** ผู้เรียนสั่งงาน router ด้วยภาษาธรรมชาติอย่างปลอดภัย และต่อยอดเป็นแอปพลิเคชันมอนิเตอร์ของตัวเองได้
**ทุกอย่างรันบนเครื่องผู้เรียน** ไม่ต้องใช้อุปกรณ์จริง: CHR และโค้ดรันใน Docker (Windows ผ่าน WSL2) หรือ UTM + OrbStack (Mac)

```
 ┌──────────────┐   prompt    ┌─────────┐   HTTPS API   ┌──────────────────┐
 │  ผู้เรียน     │ ──────────▶ │  Cline  │ ────────────▶ │ DeepSeek API     │
 │  (VS Code)   │ ◀────────── │ (agent) │ ◀──────────── │ deepseek-chat    │
 └──────────────┘   diff/ผล    └────┬────┘               └──────────────────┘
                                   │ docker compose run … / MCP tool
                                   ▼
            ┌───────────────── Docker ──────────────────┐
            │  tools / mcp_server / app  (Python)        │   REST API    ┌──────────────────┐
            │  guardrail: plan → approve → apply → undo  │ ────────────▶ │ MikroTik CHR     │
            │  dashboard :8000                           │ ◀──────────── │ Windows: container│
            └────────────────────────────────────────────┘               │ Mac: UTM VM      │
                                                                         └──────────────────┘
```

## เลือกสภาพแวดล้อมตาม OS

| | Windows 11 | macOS (Apple Silicon) |
|---|---|---|
| Linux layer | WSL2 + Ubuntu | — |
| Docker | Docker Engine ใน WSL (หรือ Docker Desktop backend WSL2) | **OrbStack** (แนะนำ, เบาและเร็ว) หรือ Docker Desktop |
| MikroTik CHR | container `chr-lab` (QEMU + **KVM** ใน WSL2) | **UTM** + CHR **arm64** image (Apple Hypervisor) |
| VS Code | Remote - WSL (Cline รันใน WSL) | ปกติ |
| `.env` | `COMPOSE_PROFILES=chr`, `MT_HOST=chr` | `COMPOSE_PROFILES=` (ว่าง), `MT_HOST=192.168.64.x` |

> ทำไม Mac ไม่รัน CHR ใน Docker: Docker บน Mac ไม่มี KVM → QEMU ต้องจำลอง CPU ด้วยซอฟต์แวร์ ช้ามาก ส่วน UTM ใช้ Hypervisor.framework จึงเร็วเท่า VM ปกติ

## ตารางเวลา (6 ชั่วโมง)

| เวลา | Module | เนื้อหา | Lab |
|---|---|---|---|
| 0:00–0:45 | [M0 — Setup](docs/M0-setup.md) | แนวคิด Vibe Infrastructure, WSL2/Docker หรือ OrbStack, Cline + DeepSeek, `.clinerules` | Cline ตอบคำถามแรก + อ่าน repo |
| 0:45–1:30 | [M1 — CHR Lab](docs/M1-chr-lab.md) | บูต CHR (Docker/UTM), baseline ปลอดภัย, user สิทธิ์จำกัด, `.env` | `docker compose run --rm tools` ต่อ CHR ได้ |
| 1:30–2:30 | [M2 — Read-only Vibe](docs/M2-readonly.md) | ให้ AI อ่านสถานะ: resource, interface, bridge/VLAN, log | รายงานสุขภาพ router ด้วย prompt |
| 2:30–2:45 | — | พัก | — |
| 2:45–4:00 | [M3 — Config with Guardrails](docs/M3-config-guardrails.md) | Backup → Plan → Diff → Approve → Apply → Verify → Rollback | สร้าง VLAN + access/trunk port ด้วย AI |
| 4:00–5:00 | [M4 — MCP Server](docs/M4-mcp-server.md) | MCP server (ใน Docker) ให้ Cline เรียก tool ของ CHR โดยตรง | ต่อ `mcp_server/` เข้ากับ Cline |
| 5:00–5:45 | [M5 — Monitoring App](docs/M5-monitoring-app.md) | Poller + Dashboard + Alert (Infrastructure → Application) | Vibe-code dashboard ของตัวเอง |
| 5:45–6:00 | [M6 — Wrap-up](docs/M6-wrapup.md) | ความปลอดภัย, ค่าใช้จ่าย token, ข้อจำกัดของ AI, ต่อยอดสู่อุปกรณ์จริง | แบบประเมิน |

## โครงสร้าง repo

```
compose.yaml            chr (Windows) + tools (CLI) + dashboard
docker/chr/             image CHR x86_64 ใน QEMU (KVM)
docker/tools/           Python runtime สำหรับ tools / mcp_server / app
.clinerules/            กฎที่ Cline ต้องทำตามทุกครั้ง (guardrail)
docs/                   คู่มือแต่ละ module (ภาษาไทย)
lab/chr-baseline.rsc    สคริปต์ตั้งค่าเริ่มต้นของ CHR
tools/                  Python CLI: client, check, inventory, backup, plan/apply, monitor
mcp_server/             MCP server สำหรับ Cline
app/                    Dashboard มอนิเตอร์ (FastAPI + HTML)
changes/                เฉลย change file ของ M3
prompts/                ตัวอย่าง prompt
```

## Quick start

**Windows (ใน terminal ของ WSL Ubuntu):**
```bash
git clone https://github.com/nuttkku/ai-vibe-infrastructure-deepseek.git && cd ai-vibe-infrastructure-deepseek
cp .env.example .env                      # ค่า default ใช้กับ Windows/Docker ได้เลย
docker compose up -d --build              # บูต CHR + dashboard (ครั้งแรกโหลด image ~1-3 นาที)
ssh -p 2222 admin@localhost               # ตั้งรหัส admin แล้ว paste lab/chr-baseline.rsc
docker compose run --rm tools             # = python tools/check.py
```

**Mac:** ติดตั้ง CHR ใน UTM ตาม [M1](docs/M1-chr-lab.md#mac--utm) แล้ว
```bash
cp .env.example .env    # แก้ COMPOSE_PROFILES= (ว่าง) และ MT_HOST=<IP ของ CHR>
docker compose up -d --build && docker compose run --rm tools
```

## สิ่งที่ผู้เรียนต้องเตรียม

- **Windows 11** (เปิด Virtualization ใน BIOS) หรือ **Mac Apple Silicon**, RAM ≥ 8 GB, disk ว่าง ≥ 10 GB
- **VS Code** + **Git**
- **DeepSeek API key** (https://platform.deepseek.com) เติมเครดิตขั้นต่ำ — ทั้งวันใช้ราว 1–3 USD ต่อคน
- ติดตั้งล่วงหน้าตาม [M0](docs/M0-setup.md) ก่อนวันอบรม (เน็ตในห้องอาจช้า)

## กฎเหล็กของ workshop

1. ฝึกบน **CHR ใน lab เท่านั้น** — ห้ามชี้ `.env` ไปที่ router production
2. **ปิด Auto-approve** สำหรับ "Execute commands" ใน Cline เสมอ
3. ทุกการเปลี่ยนแปลงต้องผ่าน `tools/apply.py` (backup + dry-run + confirm) — ห้ามให้ AI ยิง REST เองตรง ๆ
4. ห้ามใส่ password / API key ใน prompt หรือ commit — อยู่ใน `.env` เท่านั้น
