# 🛡️ M3 — Config with Guardrails: VLAN ด้วย AI (75 นาที)

## 🎯 เป้าหมาย
ให้ AI ตั้งค่า VLAN บน CHR ผ่าน workflow ที่ปลอดภัย:

```
 Intent ─▶ Inventory ─▶ Change file ─▶ Dry-run plan ─▶ คนอนุมัติ ─▶ Backup ─▶ Apply ─▶ Verify
                                                                                    └─▶ Undo (ถ้าผิด)
```

## 🚧 1. Guardrail ใน `tools/apply.py` (10 นาที — อ่านโค้ดด้วยกัน)

| Guardrail | ป้องกันอะไร |
|---|---|
| `ALLOWED_PATHS` | AI แก้ได้เฉพาะเมนู bridge/vlan/ip address/dhcp ฯลฯ — ไม่ใช่ user, service, firewall |
| `MT_MGMT_INTERFACES` | ห้ามแตะพอร์ต/IP management |
| Dry-run เป็นค่าเริ่มต้น | ต้องพิมพ์ `--yes` เอง |
| `RISKY_FIELDS` | `vlan-filtering`, `frame-types`, `disabled` ต้องมี `--i-have-console` |
| match ต้องเจอ ≤ 1 รายการ | กันการแก้ผิดหลายรายการพร้อมกัน |
| backup + undo journal | ย้อนกลับได้ทันที |
| verify | ตรวจว่าค่าบนอุปกรณ์ตรงกับที่ขอจริง |

และใน `.clinerules/01-safety.md` ห้าม AI ยิง REST เอง / ใส่ `--yes` เอง

## 🔥 2. Warm-up (10 นาที) — label พอร์ต

```bash
docker compose run --rm tools python tools/apply.py changes/30-port-descriptions.yaml         # ดู plan
docker compose run --rm tools python tools/apply.py changes/30-port-descriptions.yaml --yes   # apply
docker compose run --rm tools python tools/apply.py changes/30-port-descriptions.yaml         # รอบสอง → "Nothing to do" (idempotent)
```

## 🧠 3. Lab 3.1 — ให้ AI ออกแบบ VLAN (25 นาที)

Cline **Plan mode**:
```
ต้องการแบ่ง VLAN บน bridge1:
- VLAN 10 "users": ether3, ether4 เป็น access
- VLAN 20 "iot": ether5 เป็น access
- ether2 เป็น trunk ส่งทั้ง 10 และ 20
ตรวจสถานะปัจจุบันก่อน แล้วเสนอแผนเป็น change file 2 ไฟล์ตามกฎใน .clinerules
(ไฟล์แรก VLAN table + pvid, ไฟล์สองเปิด vlan-filtering)
```

เมื่อพอใจกับแผน → สลับ **Act mode** ให้ AI สร้างไฟล์และรัน dry-run
เทียบกับเฉลย: [changes/10-vlan-users.yaml](../changes/10-vlan-users.yaml), [changes/20-enable-vlan-filtering.yaml](../changes/20-enable-vlan-filtering.yaml)

## 🚀 4. Lab 3.2 — Apply และทดสอบ (15 นาที)

ใช้ไฟล์ที่ AI สร้าง (ตัวอย่างชื่อ `11-...`, `21-...`) หรือใช้เฉลย `10-...`, `20-...` แทนได้

```bash
docker compose run --rm tools python tools/apply.py changes/11-vlan-users.yaml --yes
docker compose run --rm tools python tools/apply.py changes/21-enable-vlan-filtering.yaml --yes --i-have-console
docker compose run --rm tools python tools/inventory.py --section bridge
```

ตรวจผล: ใน CHR (`ssh -p 2222 admin@localhost` หรือ console UTM) รัน `/interface bridge vlan print` — คอลัมน์ `current-tagged` / `current-untagged` ต้องตรงกับแผน
แล้วถาม Cline ให้เทียบผล inventory กับ change file อีกรอบ (AI ต้องตรวจผลงานตัวเองได้)

> CHR ใน lab ไม่มีเครื่องปลายทางต่อจริง จึงทดสอบด้วยการอ่าน state — เมื่อนำไปใช้กับ CRS/switch จริงให้ทดสอบ ping ข้าม VLAN เพิ่ม

## 💥 5. Lab 3.3 — ทำพังโดยตั้งใจ แล้ว rollback (15 นาที)

```
เปลี่ยน ether4 ไปอยู่ VLAN 20 ด้วย
```
apply แล้วทดสอบ → จากนั้นย้อนกลับ:
```bash
dir journal
docker compose run --rm tools python tools/apply.py --undo journal/<ไฟล์ล่าสุด>.json         # ดูก่อน
docker compose run --rm tools python tools/apply.py --undo journal/<ไฟล์ล่าสุด>.json --yes
docker compose run --rm tools python tools/backup.py --diff backups/<ก่อน>.rsc backups/<หลัง>.rsc
```

## 🤔 คำถามชวนคิด
- ถ้า AI เสนอให้เพิ่ม `user` ลงใน `ALLOWED_PATHS` เพื่อ "ทำงานได้ครบขึ้น" — ควรยอมไหม?
- ถ้าไม่มี mgmt port แยก การเปิด vlan-filtering ต้องระวังอะไร? (คำตอบ: ต้องมี VLAN mgmt + `bridge1` อยู่ใน tagged ก่อน)
- **Advanced:** ทำ "commit-confirm" — สร้าง `/system scheduler` ที่ย้อน config อัตโนมัติใน 5 นาทีถ้าไม่ยืนยัน

---

<div align="center">

[⬅️ 🔍 M2 Read-only](M2-readonly.md) · [🏠 หน้าหลัก](../README.md) · [🔌 M4 MCP ➡️](M4-mcp-server.md)

</div>
