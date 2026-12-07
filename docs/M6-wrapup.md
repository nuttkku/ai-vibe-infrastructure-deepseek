# 🎓 M6 — Wrap-up (15 นาที)

## ✅ สิ่งที่ได้ทำวันนี้
1. ตั้ง Cline + DeepSeek และกฎ `.clinerules`
2. บูต MikroTik CHR ใน Docker/UTM และเปิด REST API แบบจำกัดสิทธิ์
3. ให้ AI อ่าน/อธิบายอุปกรณ์ และสร้างเครื่องมือ read-only
4. ตั้ง VLAN ผ่าน workflow plan → approve → apply → verify → undo
5. สร้าง MCP server ให้ AI เรียก tool ตรง
6. ต่อยอดเป็นแอปมอนิเตอร์

## ⚠️ ข้อควรระวังก่อนใช้งานจริง

| ด้าน | แนวทาง |
|---|---|
| 🌏 ข้อมูลออกนอกองค์กร | prompt + ผลลัพธ์จาก tool ถูกส่งไป DeepSeek API — อย่าส่ง config ที่มีความลับ, IP สาธารณะ, ข้อมูลส่วนบุคคล; พิจารณานโยบายข้อมูลขององค์กร / ใช้ model ที่ host เอง |
| 🔐 สิทธิ์ | user ของ AI ต้อง least-privilege, จำกัด source IP, แยกต่อ environment |
| 🔄 การเปลี่ยนแปลง | ทุก change เป็นไฟล์ใน git + review (PR) ก่อน apply, มี maintenance window |
| 🎯 ความถูกต้อง | AI เดาคำสั่ง RouterOS ผิดได้ — ต้อง verify กับ docs และทดสอบบน lab/CHR ก่อน |
| 📜 Audit | เก็บ `journal/`, `backups/` และ log การ apply ไว้ส่วนกลาง |
| 💸 ค่าใช้จ่าย | ดู $ ต่อ task ใน Cline; ใช้ `deepseek-chat` เป็นหลัก, MCP ช่วยลด token เมื่อเทียบกับ parse ผล shell |

## 🛤️ เส้นทางต่อยอด
- นำ workflow เดียวกันไปใช้กับ CRS/router จริง: เปลี่ยน `MT_HOST`, ทดสอบบน CHR ก่อนทุกครั้ง
- ย้าย change file เข้า CI: PR → dry-run อัตโนมัติ → approve → apply
- รองรับหลายอุปกรณ์ (inventory file) + Ansible `community.routeros`
- เก็บ metrics ลง Prometheus/InfluxDB + Grafana
- ทำ commit-confirm (auto rollback) ด้วย RouterOS scheduler

## 📝 แบบประเมิน
(ผู้สอนแนบลิงก์แบบฟอร์ม)

---

<div align="center">

[⬅️ 📊 M5 Monitoring](M5-monitoring-app.md) · [🏠 หน้าหลัก](../README.md) · 🏁 จบ workshop!

</div>
