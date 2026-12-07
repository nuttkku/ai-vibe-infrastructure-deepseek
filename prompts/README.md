# 💬 Prompt library

📋 คัดลอกไปใช้ใน Cline ได้เลย — `[ ]` คือส่วนที่ต้องแก้

## 🔍 Read-only
```
สรุปสุขภาพ CHR เป็นตาราง (CPU, RAM, temp, พอร์ต UP/DOWN) และชี้จุดผิดปกติไม่เกิน 3 ข้อ
ใช้ docker compose run --rm tools python tools/inventory.py --json เท่านั้น
```
```
พอร์ตไหนมี link-downs มากกว่า [5] ครั้ง? สาเหตุที่เป็นไปได้มีอะไรบ้าง (สาย, auto-negotiation, อุปกรณ์ปลายทาง)
```
```
อธิบาย VLAN ปัจจุบันเป็นแผนภาพ ASCII และบอกปัญหาที่จะเกิดถ้าเปิด vlan-filtering ตอนนี้
```

## 🛠️ Change (ต้องผ่าน changes/*.yaml + dry-run)
```
สร้าง VLAN [30] ชื่อ "[guest]" ให้ [ether6] เป็น access และ ether2 เป็น trunk
ตรวจสถานะก่อน เขียน change file แล้ว dry-run ให้ดู ห้าม apply
```
```
ตั้ง comment ให้ทุกพอร์ตตามนี้: [ether3=PC-1, ether4=PC-2, ether5=Camera]
```
```
plan ล่าสุดมีบรรทัด RISKY — อธิบายว่าเสี่ยงอย่างไร และถ้าผิดพลาดจะกู้คืนอย่างไร
```

## 🩺 Troubleshoot
```
ping จาก [ether3] ไป [ether4] ไม่ได้ ช่วยไล่ตรวจ bridge port, pvid, frame-types และ VLAN table
บอกขั้นตอนตรวจทีละข้อ ใช้เฉพาะคำสั่ง read-only
```

## 🧑‍💻 Code
```
เพิ่ม section [neighbors] ใน tools/inventory.py อ่านจาก [ip/neighbor] แสดงทั้ง human และ --json
ห้ามแก้ส่วนอื่น แล้วรันทดสอบ
```
```
เพิ่ม endpoint /metrics แบบ Prometheus text format ใน app/main.py จาก snapshot ล่าสุด
```
