# 🛠️ M0 — Setup: Docker + Cline + DeepSeek (45 นาที)

> [!TIP]
> 📥 **ทำข้อ 2 (ติดตั้ง) ให้เสร็จก่อนวันอบรม** — การโหลด WSL, Docker image และ CHR ใช้เน็ตพอสมควร

## 🎯 เป้าหมาย
- เข้าใจแนวคิด **Vibe Infrastructure**: มนุษย์บอก "เจตนา" → AI agent วางแผน + เขียน config → มนุษย์อนุมัติ → เครื่องมือที่มี guardrail เป็นคนลงมือ
- เตรียมสภาพแวดล้อม Docker (Windows ผ่าน WSL2 / Mac ผ่าน OrbStack)
- ติดตั้ง Cline และเชื่อม DeepSeek API

## 💡 1. แนวคิด (15 นาที)

| 🐢 แบบเดิม | 🚀 Vibe Infrastructure |
|---|---|
| จำคำสั่ง CLI ทุกเมนู | อธิบายสิ่งที่ต้องการเป็นภาษาไทย |
| พิมพ์ตรงเข้าอุปกรณ์ | AI เขียน **change file** → dry-run → คนอนุมัติ |
| ตรวจผลด้วยตา | มี verify + undo journal อัตโนมัติ |
| ความรู้อยู่ในหัวคน | ความรู้อยู่ใน repo (`.clinerules`, `changes/`, git history) |
| ติดตั้งเครื่องมือบนเครื่องแต่ละคน | ทุกอย่างอยู่ใน container — เหมือนกันทุกเครื่อง |

> [!IMPORTANT]
> 🔑 **หลักสำคัญ:** AI ไม่ได้ "ควบคุม" อุปกรณ์เอง — AI ใช้ *เครื่องมือที่เราออกแบบให้ปลอดภัย* โดยมีคนเป็นผู้อนุมัติ (human-in-the-loop)

## 📦 2. ติดตั้ง

### 🪟 2A. Windows 11 — WSL2 + Docker

PowerShell (Run as Administrator):
```powershell
wsl --install -d Ubuntu-24.04      # รีบูตเมื่อถูกขอ แล้วตั้ง username/password ของ Ubuntu
wsl --update
```

ใน **Ubuntu (WSL)** — ติดตั้ง Docker Engine:
```bash
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER && sudo usermod -aG kvm $USER
# ปิด terminal แล้วเปิดใหม่ (หรือ wsl --shutdown) ให้ group มีผล
docker run --rm hello-world
ls -l /dev/kvm                      # ต้องมีไฟล์นี้ = WSL2 รองรับ KVM (nested virtualization)
```

> ถ้าใช้ **Docker Desktop** อยู่แล้ว: Settings → Resources → WSL integration → เปิดให้ Ubuntu แล้วใช้คำสั่ง `docker` จากใน Ubuntu ได้เหมือนกัน
> ถ้าไม่มี `/dev/kvm`: เปิด Virtualization (VT-x/AMD-V) ใน BIOS และตรวจว่า `C:\Users\<you>\.wslconfig` ไม่ได้ตั้ง `nestedVirtualization=false`

VS Code: ติดตั้ง extension **WSL** → กด `F1` → *WSL: Connect to WSL* → เปิดโฟลเดอร์ repo **ใน WSL** (`~/ai-vibe-infrastructure-deepseek`) — Cline จะรันคำสั่งใน Ubuntu

### 🍎 2B. macOS (Apple Silicon)

```bash
brew install --cask orbstack utm visual-studio-code
open -a OrbStack                    # ทำ setup ครั้งแรก
docker run --rm hello-world
```
- **OrbStack** = Docker สำหรับรันโค้ด (ใช้ Docker Desktop แทนได้)
- **UTM** = VM สำหรับรัน CHR arm64 (ตั้งค่าใน [M1](M1-chr-lab.md#mac-utm))

### 🤖 2C. ทุก OS — Cline + DeepSeek

1. VS Code → Extensions → **Cline** → Install (Windows: ติดตั้งใน WSL window ให้ขึ้นว่า *Install in WSL*)
2. https://platform.deepseek.com → **API Keys** → Create → คัดลอก key (แสดงครั้งเดียว) → **Top up** เครดิต
3. Cline → ⚙ Settings → **API Provider: DeepSeek**
   - API Key: วาง key
   - Model: `deepseek-chat` (เร็ว ถูก ใช้เป็นหลัก) / `deepseek-reasoner` (คิดละเอียด ใช้ใน Plan mode)
   - > ชื่อ model อาจเปลี่ยนตามรุ่นใหม่ — ดูรายการล่าสุดใน docs ของ DeepSeek
4. **Auto-approve:** เปิดได้เฉพาะ *Read files* — **ปิด** Edit files และ **Execute commands**

### 📥 2D. Clone และ build

```bash
git clone https://github.com/nuttkku/ai-vibe-infrastructure-deepseek.git
cd ai-vibe-infrastructure-deepseek
cp .env.example .env
echo "HOST_UID=$(id -u)"; echo "HOST_GID=$(id -g)"   # ใส่ค่าที่ได้ลง .env
docker compose build                                   # Windows: build ทั้ง chr + tools
code .
```

## 🧪 3. Lab แรก (15 นาที)

ใน Cline เลือก **Plan mode** แล้วพิมพ์:

```
อ่าน README.md, compose.yaml, .clinerules/ และ tools/apply.py แล้วสรุปให้ฟังว่า
1) ส่วนไหนรันใน container ไหน  2) workshop นี้ป้องกันไม่ให้ AI ทำ router พังได้อย่างไร เป็นข้อ ๆ
```

สังเกต:
- Cline ขออนุญาตอ่านไฟล์ทีละไฟล์ (หรือ auto ถ้าเปิด read)
- ค่าใช้จ่าย token แสดงที่หัวงาน (ดู $ ต่อ task)
- Cline อ้างอิง `.clinerules` โดยอัตโนมัติ

✅ **Checkpoint:** ทุกคนเห็นคำตอบจาก DeepSeek ใน Cline และ `docker compose build` ผ่าน

---

<div align="center">

⬅️ — · [🏠 หน้าหลัก](../README.md) · [🛰️ M1 CHR Lab ➡️](M1-chr-lab.md)

</div>
