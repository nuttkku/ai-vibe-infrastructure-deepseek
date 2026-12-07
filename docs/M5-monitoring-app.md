# M5 — Monitoring App: Infrastructure → Application (45 นาที)

## เป้าหมาย
ต่อยอดจากการ "สั่ง" อุปกรณ์ ไปเป็น "แอปพลิเคชัน" ที่คนอื่นใช้ได้: poller + API + dashboard + alert

```
CRS ──REST──▶ Poller (tools/monitor.py) ──▶ FastAPI (app/main.py) ──JSON──▶ Browser (app/static/index.html)
                     │
                     └─▶ data/metrics.csv  (เก็บย้อนหลัง)
```

## 1. Poller แบบ CLI (10 นาที)

```powershell
python tools/monitor.py --interval 5
```
- คำนวณ bps จากผลต่าง `rx-byte`/`tx-byte` ระหว่าง 2 รอบ
- util % = bps / ความเร็ว link ที่ negotiate ได้ (`interface/ethernet/monitor` → `rate`)
- alert: LINK DOWN, HIGH CPU, HIGH TEMP, HIGH UTIL (ค่า threshold ใน `.env`)

ทดสอบ: ถอดสาย ether3 → ต้องเห็น `ALERT: LINK DOWN ether3`

## 2. Dashboard อ้างอิง (5 นาที)

```powershell
uvicorn app.main:app --reload --port 8000
```
เปิด http://localhost:8000 — KPI, port grid (คลิกเลือกพอร์ต), กราฟ throughput, alert list

## 3. Lab 5.1 — Vibe-code ฟีเจอร์ของตัวเอง (25 นาที, เลือก 1–2 ข้อ)

| ระดับ | Prompt ตั้งต้น |
|---|---|
| ง่าย | "เพิ่มการ์ดแสดง VLAN table จาก bridge ใน dashboard (เพิ่ม endpoint /api/vlans ที่ใช้ inventory.collect)" |
| ง่าย | "ให้พอร์ตที่ util > 50% เป็นสีเหลือง > 80% เป็นสีแดง" |
| กลาง | "ส่ง alert เข้า LINE / Telegram / Discord webhook เมื่อมี LINK DOWN (URL อยู่ใน .env ชื่อ ALERT_WEBHOOK_URL)" |
| กลาง | "เพิ่ม endpoint /metrics รูปแบบ Prometheus เพื่อให้ Grafana ดึงได้" |
| ยาก | "ปุ่ม 'อธิบายสถานะ' ที่ส่ง snapshot ล่าสุดไปให้ DeepSeek API สรุปเป็นภาษาไทย (key ใน .env ชื่อ DEEPSEEK_API_KEY, base_url https://api.deepseek.com, ใช้ openai SDK)" |

กติกา: dashboard เป็น **read-only** — ห้ามมีปุ่มที่แก้ config อุปกรณ์

## 4. Demo (5 นาที)
สุ่ม 2–3 กลุ่มโชว์ฟีเจอร์ + prompt ที่ใช้ + ปัญหาที่ AI ทำผิดแล้วแก้อย่างไร
