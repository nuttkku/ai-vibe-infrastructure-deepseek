# 🔍 M2 — Read-only Vibe: ให้ AI อ่านและอธิบายอุปกรณ์ (60 นาที)

## 🎯 เป้าหมาย
- ใช้ Cline ดึงข้อมูลจาก CHR ผ่าน `tools/inventory.py` แล้วสรุปเป็นภาษาคน
- ฝึกเขียน prompt ที่ชัด: **บริบท + งาน + รูปแบบผลลัพธ์ + ข้อจำกัด**
- ให้ AI ต่อยอดเครื่องมือ read-only เอง (vibe coding ฝั่งปลอดภัย)

## ✋ 1. ลองด้วยมือก่อน (5 นาที)

```bash
docker compose run --rm tools python tools/inventory.py
docker compose run --rm tools python tools/inventory.py --section bridge --json
```

## 🩻 2. ให้ AI ทำ (Act mode) — Lab 2.1 รายงานสุขภาพ

```
รัน docker compose run --rm tools python tools/inventory.py --json แล้วเขียนรายงานสุขภาพ CHR เป็นภาษาไทย
ในรูปแบบตาราง: CPU, RAM, อุณหภูมิ, พอร์ตที่ UP/DOWN, พอร์ตที่ link-downs สูงผิดปกติ
ปิดท้ายด้วย "สิ่งที่ควรตรวจต่อ" ไม่เกิน 3 ข้อ บันทึกเป็น reports/health-<วันที่>.md
```

สังเกตว่า Cline: (1) ขออนุมัติรันคำสั่ง (2) อ่านผล JSON (3) สร้างไฟล์ → ให้ตรวจก่อนกด Save

## 🗺️ 3. Lab 2.2 อธิบาย VLAN ปัจจุบัน

```
ดู bridge และ VLAN table ของอุปกรณ์ แล้ววาดแผนภาพ ASCII ว่าพอร์ตไหนอยู่ VLAN ไหน
tagged/untagged อย่างไร และบอกว่าถ้าเปิด vlan-filtering ตอนนี้จะเกิดอะไรขึ้น
```

> [!TIP]
> 🧐 คำถามท้าย lab: AI ตอบถูกไหม? ตรวจกับ WinBox `Bridge > VLANs` — นี่คือนิสัยสำคัญ: **verify AI ทุกครั้ง**

## 🧑‍💻 4. Lab 2.3 Vibe-code เครื่องมือ read-only ใหม่

```
เพิ่ม section "neighbors" ใน tools/inventory.py ที่อ่าน /ip/neighbor
(แสดง interface, identity, address, platform) ทั้งแบบ human และ --json
ห้ามแก้ส่วนอื่นของไฟล์ แล้วรันทดสอบ
```

ต่อยอด (ถ้าเหลือเวลา):
- section `dhcp-leases` จาก `ip/dhcp-server/lease`
- section `routes` จาก `ip/route` (dst-address, gateway, distance, active)

## ✍️ 5. สรุป — Prompt pattern ที่ใช้ได้ดีกับ DeepSeek

| องค์ประกอบ | ตัวอย่าง |
|---|---|
| บริบท | "อุปกรณ์เป็น MikroTik CHR RouterOS 7, ether1 คือ mgmt" |
| งาน | "หาพอร์ตที่มี link-downs มากกว่า 5" |
| รูปแบบ | "ตาราง markdown 3 คอลัมน์" |
| ข้อจำกัด | "ห้ามแก้ config, ใช้ tools/inventory.py เท่านั้น" |

ดูตัวอย่างเพิ่มที่ [prompts/](../prompts/)

---

<div align="center">

[⬅️ 🛰️ M1 CHR Lab](M1-chr-lab.md) · [🏠 หน้าหลัก](../README.md) · [🛡️ M3 Guardrails ➡️](M3-config-guardrails.md)

</div>
