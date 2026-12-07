# M0 — Setup: Cline + DeepSeek (45 นาที)

## เป้าหมาย
- เข้าใจแนวคิด **Vibe Infrastructure**: มนุษย์บอก "เจตนา" → AI agent วางแผน + เขียน config → มนุษย์อนุมัติ → เครื่องมือที่มี guardrail เป็นคนลงมือ
- ติดตั้ง Cline และเชื่อม DeepSeek API ได้
- รู้จัก Plan / Act mode, การอนุมัติคำสั่ง, `.clinerules`

## 1. แนวคิด (15 นาที)

| แบบเดิม | Vibe Infrastructure |
|---|---|
| จำคำสั่ง CLI ทุกเมนู | อธิบายสิ่งที่ต้องการเป็นภาษาไทย |
| พิมพ์ตรงเข้าอุปกรณ์ | AI เขียน **change file** → dry-run → คนอนุมัติ |
| ตรวจผลด้วยตา | มี verify + undo journal อัตโนมัติ |
| ความรู้อยู่ในหัวคน | ความรู้อยู่ใน repo (`.clinerules`, `changes/`, git history) |

**หลักสำคัญ:** AI ไม่ได้ "ควบคุม" อุปกรณ์เอง — AI ใช้ *เครื่องมือที่เราออกแบบให้ปลอดภัย* โดยมีคนเป็นผู้อนุมัติ (human-in-the-loop)

## 2. ติดตั้ง (15 นาที)

1. VS Code → Extensions → ค้นหา **Cline** → Install
2. สมัคร https://platform.deepseek.com → **API Keys** → Create → คัดลอก key (แสดงครั้งเดียว)
3. เติมเครดิต (Top up) — ขั้นต่ำพอสำหรับทั้งวัน
4. เปิด Cline (ไอคอนด้านซ้าย) → ⚙ Settings → **API Provider: DeepSeek**
   - API Key: วาง key
   - Model: `deepseek-chat` (เร็ว ถูก ใช้เป็นหลัก) / `deepseek-reasoner` (คิดละเอียด ใช้ใน Plan mode ได้)
   - > ชื่อ model อาจเปลี่ยนตามรุ่นใหม่ของ DeepSeek — ดูรายการล่าสุดในหน้า docs ของ DeepSeek
5. **Auto-approve:** เปิดได้เฉพาะ *Read files* — **ปิด** Edit files และ **Execute commands**

## 3. เตรียม repo

```powershell
git clone https://github.com/nuttkku/ai-vibe-infrastructure-deepseek.git
cd ai-vibe-infrastructure-deepseek
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
code .
```

## 4. Lab แรก (15 นาที)

ใน Cline เลือก **Plan mode** แล้วพิมพ์:

```
อ่าน README.md, .clinerules/ และ tools/apply.py แล้วสรุปให้ฟังว่า
workshop นี้ป้องกันไม่ให้ AI ทำอุปกรณ์พังได้อย่างไรบ้าง เป็นข้อ ๆ
```

สังเกต:
- Cline ขออนุญาตอ่านไฟล์ทีละไฟล์ (หรือ auto ถ้าเปิด read)
- ค่าใช้จ่าย token แสดงที่หัวงาน (ดู $ ต่อ task)
- Cline อ้างอิง `.clinerules` โดยอัตโนมัติ

**Checkpoint:** ทุกคนเห็นคำตอบจาก DeepSeek ใน Cline
