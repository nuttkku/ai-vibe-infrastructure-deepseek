# 🛰️ M1 — CHR Lab & Baseline (45 นาที)

**MikroTik CHR (Cloud Hosted Router)** คือ RouterOS v7 ตัวเต็มในรูปแบบ VM — เมนู REST API, bridge, VLAN, IP, DHCP เหมือน router จริง
ใช้ฟรีโดยไม่มี license (จำกัดความเร็ว 1 Mbps ต่อ interface — พอสำหรับ lab ตั้งค่าและมอนิเตอร์)

## 🗺️ Topology (ในเครื่องผู้เรียน)

```
 Windows / WSL2                                          Mac
 ┌──────────────────── Docker ───────────────────┐       ┌───── OrbStack ─────┐   ┌──────── UTM ────────┐
 │ tools / dashboard ──https://chr:443──▶ chr-lab │       │ tools / dashboard  │──▶│ CHR arm64           │
 │                              (QEMU + KVM)     │       └────────────────────┘   │ ether1 192.168.64.x │
 │  ether1 = NAT 10.0.2.15  (mgmt)               │                                │ ether2-6 host-only  │
 │  ether2..ether6 = lab ports (ไม่ได้ต่อที่ใด)     │                                └─────────────────────┘
 └───────────────────────────────────────────────┘
   host: localhost:8443 (REST/WebFig) :2222 (SSH) :8291 (WinBox)
```

- **ether1 = management** อยู่นอก bridge และถูกป้องกันโดย `MT_MGMT_INTERFACES` → AI แก้ไม่ได้ เปิด vlan-filtering แล้วไม่หลุด
- **ether2–ether6** อยู่ใน `bridge1` สำหรับฝึก VLAN

## 🪟 Windows — CHR ใน Docker

```bash
docker compose up -d            # COMPOSE_PROFILES=chr ใน .env → start chr-lab + dashboard
docker compose logs -f chr      # ต้องเห็น ">>> KVM acceleration enabled" และ "MikroTik ... Login:"
```
CHR บูตเสร็จใน ~20 วินาที จากนั้น:
```bash
ssh -p 2222 admin@localhost     # รหัสว่าง → ระบบให้ตั้งรหัสใหม่
```
- Serial console (กู้คืนเมื่อ SSH/REST พัง): `docker attach chr-lab` → Enter (ออก: `Ctrl-P` แล้ว `Ctrl-Q`)
- WinBox (Windows) ต่อที่ `127.0.0.1:8291`
- รีเซ็ต CHR ใหม่หมด: `docker compose down && docker volume rm ai-vibe-infra_chr-disk`

<a id="mac-utm"></a>

## 🍎 Mac — UTM

1. ดาวน์โหลด **CHR arm64** จาก https://mikrotik.com/download → *Cloud Hosted Router* → `chr-<version>-arm64.img.zip` แล้วแตกไฟล์
2. UTM → **Create a New Virtual Machine** → **Virtualize** → **Other**
   - Boot Device: *None* · Memory 512 MB · CPU 1
   - Storage: ลบ disk ที่สร้างให้ทิ้ง → **Import** ไฟล์ `chr-...-arm64.img` (Interface: VirtIO)
   - Network: **Shared Network** (= ether1 mgmt)
3. ก่อนบูต → Edit → **Network** → เพิ่ม Network Device อีก 5 ตัว Mode **Host Only** (= ether2-6)
4. ตรวจว่า System → UEFI Boot เปิดอยู่ แล้ว Start → login `admin` (รหัสว่าง) → ตั้งรหัสใหม่
5. ดู IP: `/ip address print` → เช่น `192.168.64.5/24` บน ether1
6. ใน `.env`: `COMPOSE_PROFILES=` (ว่าง), `MT_HOST=192.168.64.5`

## 🔐 Baseline (ทุก OS, 10 นาที)

เปิด [lab/chr-baseline.rsc](../lab/chr-baseline.rsc) → copy ทั้งบล็อก `{ ... }` → paste ใน terminal ของ CHR
ต้องเห็น `baseline OK`

| สิ่งที่ตั้ง | เหตุผล |
|---|---|
| ปิด `www`, `api`, `telnet`, `ftp` | เหลือแค่ HTTPS (REST), SSH, WinBox |
| service `address=$mgmtNet` | เข้าได้เฉพาะจาก private network (CHR เห็น IP จริงของ client เช่น Docker 172.x / UTM 192.168.64.1) — ใช้กับ router จริงต้องแคบลง |
| user `cline` group `ai-operator` | AI ไม่มีสิทธิ์ `policy`, `password`, `reboot`, `sensitive`, `ssh` |
| ether1 ไม่อยู่ใน bridge | เปิด vlan-filtering แล้ว management ไม่หลุด |
| serial console (Docker attach / UTM window) | ช่องทางกู้คืนเมื่อ IP config พัง |

## 🔌 ทดสอบการเชื่อมต่อ

```bash
docker compose run --rm tools                     # = python tools/check.py
```
```
[OK] connected to chr as 'cline'
  identity : chr-lab
  board    : CHR QEMU Standard PC (i440FX + PIIX, 1996)  license=free
  RouterOS : 7.x  uptime=...
```
แล้ว `docker compose run --rm tools python tools/backup.py` ต้องได้ไฟล์ใน `backups/`

> [!TIP]
> ⚡ **ทางลัด:** `alias t='docker compose run --rm tools python'` → `t tools/inventory.py`

## 🩺 Troubleshooting

| อาการ | สาเหตุที่พบบ่อย |
|---|---|
| `error gathering device information ... /dev/kvm` ตอน `up` | WSL ไม่มี KVM (ดู M0) หรือรันบน Mac โดยลืมล้าง `COMPOSE_PROFILES` |
| log `WARNING: /dev/kvm not available` | user ไม่อยู่ใน group `kvm` → `sudo usermod -aG kvm $USER` แล้ว `wsl --shutdown` |
| `connection failed` | CHR ยังบูตไม่เสร็จ, `MT_HOST` ผิด, `www-ssl` ยังไม่เปิด (ยังไม่ได้รัน baseline) |
| `HTTP 401` | user/password ใน `.env` ไม่ตรงกับ baseline |
| `not enough permissions` | user `cline` ถูกออกแบบให้สิทธิ์น้อย — งานที่ต้องใช้สิทธิ์สูง (binary backup, user, reboot) ให้มนุษย์ทำด้วย admin |
| เข้าได้แค่ก่อนรัน baseline, หลังรันเข้าไม่ได้ (SSL EOF / SSH ถูกตัด) | `mgmtNet` ไม่ครอบ IP ของ client → เข้า console ดู `/user active print` แล้วแก้ `/ip service set www-ssl,ssh,winbox address=...` |
| ไฟล์ใน `backups/` เป็นของ root | ตั้ง `HOST_UID`/`HOST_GID` ใน `.env` |

---

<div align="center">

[⬅️ 🛠️ M0 Setup](M0-setup.md) · [🏠 หน้าหลัก](../README.md) · [🔍 M2 Read-only ➡️](M2-readonly.md)

</div>
