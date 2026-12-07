# M1 — Lab Topology & CRS Baseline (45 นาที)

## Topology (ต่อกลุ่ม)

```
   Notebook ──(ether1 / MGMT 192.168.88.0/24)── CRS-lab-gN ──(ether2 trunk)── upstream / กลุ่มข้างเคียง
                                                   │
                                     ether3, ether4 → PC/Notebook VLAN 10 (users)
                                     ether5         → อุปกรณ์ VLAN 20 (iot)
```

- **ether1 = management** อยู่นอก bridge และถูกป้องกันโดย `MT_MGMT_INTERFACES` → AI แก้ไม่ได้ ทำให้เปิด vlan-filtering แล้วไม่หลุด
- ether2–ether8 อยู่ใน `bridge1` (ยังไม่เปิด vlan-filtering)

## 1. รีเซ็ตและลง baseline (ผู้สอนเตรียมล่วงหน้าได้)

1. WinBox → เชื่อมด้วย MAC → `System > Reset Configuration` → ติ๊ก **No Default Configuration**
2. หลังบูต เข้า WinBox ด้วย MAC อีกครั้ง → New Terminal
3. แก้ `:local groupNo` ใน [lab/crs-baseline.rsc](../lab/crs-baseline.rsc) แล้ว paste ทั้งไฟล์
4. ตั้ง IP notebook (หรือรับ DHCP) ใน 192.168.88.0/24

> ต้องใช้ RouterOS **v7.15 ขึ้นไป** (มี policy `rest-api` และ REST `/execute`)

## 2. ทำความเข้าใจความปลอดภัยของ baseline (10 นาที)

| สิ่งที่ตั้ง | เหตุผล |
|---|---|
| ปิด `www`, `api`, `telnet`, `ftp` | เหลือแค่ HTTPS (REST), SSH, WinBox |
| `www-ssl address=192.168.88.0/24` | REST API เข้าได้เฉพาะจาก mgmt subnet |
| user `cline` group `ai-operator` | AI ไม่มีสิทธิ์ `policy`, `password`, `reboot`, `sensitive`, `ssh` |
| MAC-WinBox เปิดไว้ | ช่องทางกู้คืนถ้า IP config พัง |

## 3. ตั้งค่า `.env` และทดสอบ

```powershell
copy .env.example .env
notepad .env          # MT_HOST, MT_USER=cline, MT_PASS
python tools/check.py
```

ผลที่คาดหวัง:
```
[OK] connected to 192.168.88.1 as 'cline'
  identity : crs-lab-g1
  model    : CRS326-24G-2S+  serial=...
  RouterOS : 7.x  uptime=...
```

## 4. ทดสอบสิทธิ์ก่อนเข้า M3 (ผู้สอน)

```powershell
python tools/backup.py      # ต้องได้ backups/crs-lab-gN-....rsc
```
หากได้ `HTTP 403 ... not enough permissions` ให้เพิ่ม policy ที่ขาดให้ group `ai-operator` (เช่น `ftp` สำหรับสร้างไฟล์ backup) แล้วจดไว้ — ให้สิทธิ์เพิ่มทีละตัวเท่าที่จำเป็น

## Troubleshooting

| อาการ | สาเหตุที่พบบ่อย |
|---|---|
| `connection failed` | IP notebook ไม่อยู่ใน 192.168.88.0/24, `www-ssl` ปิด, สายผิดพอร์ต |
| `HTTP 401` | user/password ใน `.env` ผิด |
| `SSL: CERTIFICATE_VERIFY_FAILED` | ตั้ง `MT_VERIFY_TLS=false` (lab) หรือ export CA cert แล้วชี้ path |
| `HTTP 400 no such command` | RouterOS เก่ากว่า 7.15 |
