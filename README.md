# เครื่องมือวิเคราะห์ JFET — Lab 05 (ENG29 2121)

โปรแกรม Python ขนาดเล็กที่ตรวจสอบได้ง่าย สำหรับคำนวณ **ลักษณะสมบัติถ่ายโอนกระแสตรง (DC transfer characteristic)** และ **จุดทำงานแบบ self-bias กระแสตรง** ของ JFET ช่องนชนิดหนึ่ง (N-channel) ตามแบบจำลอง Shockley แบบอุดมคติที่ใช้ในใบงาน

## กราฟลักษณะสมบัติถ่ายโอน

![ลักษณะสมบัติถ่ายโอนของ N-channel JFET — ID (mA) เทียบ VGS (V)](outputs/transfer_curve.png)

*ภาพที่ 1 · กราฟที่สร้างจากคำสั่ง `python -m src.cli transfer --idss 8 --vp -4 --plot` — แกน x คือ `VGS (V)`, แกน y คือ `ID (mA)` และแต่ละจุดคือค่าที่คำนวณจากสมการ Shockley ที่ช่วง `−4 V ≤ VGS ≤ 0 V`*

## หลักการเรื่องหน่วย (สำคัญมาก)

กระแสทุกค่าใช้หน่วย **mA**, ความต้านทานทุกค่าใช้หน่วย **kΩ** และแรงดันทุกค่าใช้หน่วย **V**
เมื่อใช้หน่วยตามนี้ `mA × kΩ = V` ดังนั้น `VGS = −ID·RS` จึงไม่ต้องแปลงหน่วยเพิ่ม
**ห้ามนำหน่วยชุดนี้ไปผสมกับหน่วย SI (A, Ω) โดยไม่แปลงค่าก่อน**

## แบบจำลองและขอบเขตการใช้งาน

- `ID = IDSS (1 − VGS/VP)²` เฉพาะช่วง `VP ≤ VGS ≤ 0` โดย `VP < 0` สำหรับ JFET ช่องน
- ถ้า `VGS ≤ VP` → ตัด (cutoff) `ID ≈ 0`; ถ้า `VGS > 0` → ปฏิเสธ (อยู่นอกขอบเขต Lab นี้)
- Self-bias: `VGS = −ID·RS`, `VDS = VDD − ID(RD + RS)`
- จุดทำงาน Q คือ **รากที่เป็นไปได้ทางฟิสิกส์เดียว** ในช่วง `VP ≤ VGS ≤ 0` หาด้วยวิธี bisection บน `VGS` (ฟังก์ชันมีทิศทางเดียวในช่วงนี้ จึงตัดรากที่ไม่ถูกต้องทิ้งโดยอัตโนมัติ)
- เงื่อนไขตรวจบริเวณ saturation: `VDS ≥ VGS − VP` ถ้าไม่ผ่าน โปรแกรมจะแจ้ง **WARNING** แทนการอ้างว่าผลที่ได้เป็นจุดทำงานที่ถูกต้อง

## การเตรียมใช้งาน

```bash
python --version          # ใช้ Python 3.12
git --version
python -c "import matplotlib"   # จำเป็นเฉพาะตัวเลือก --plot
python -m pip install matplotlib  # หากการตรวจด้านบนล้มเหลว
```

## วิธีรัน

พิมพ์ตารางลักษณะสมบัติถ่ายโอนตั้งแต่ VP ถึง 0 V และสร้างกราฟ:

```bash
python -m src.cli transfer --idss 8 --vp -4 --plot
```

หาจุดทำงาน self-bias — กรณีปกติ:

```bash
python -m src.cli self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
```

ผลที่คาดหวัง:

```text
IDQ   = 2.000 mA
VGSQ  = -2.000 V
VDSQ  = 9.000 V
VGS-VP= 2.000 V
Status: VALID
```

หาจุดทำงาน self-bias — กรณีที่แบบจำลองใช้ไม่ได้ (VDD ต่ำ):

```bash
python -m src.cli self-bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

ผลที่คาดหวัง: `VDSQ = 0.000 V`, `Status: WARNING` พร้อมข้อความ
`WARNING: VDS < VGS - VP; Shockley saturation model not applicable (device is not in pinch-off/saturation).`

รันการทดสอบอัตโนมัติ:

```bash
python -m unittest discover -s tests -v
```

## ตารางตรวจสอบผล (Step 7 — J1–J6)

ค่าในคอลัมน์ **Observed** คัดจากผลรันจริงของโปรแกรม (รายละเอียดและการคำนวณด้วยมืออยู่ใน [`docs/validation.md`](docs/validation.md))

| Case | อินพุตหรือเงื่อนไข | สิ่งที่ตรวจ | Observed | ผล |
|---|---|---|---|---|
| J1 | `IDSS = 8 mA, VP = −4 V, VGS = 0 V` | ที่ `VGS = 0` ต้องได้ `ID = IDSS` | `8.0 mA` | **PASS** |
| J2 | ค่าเดิม และ `VGS = VP` (หรือต่ำกว่า) | กระแสที่ cutoff ต้องเข้าใกล้ศูนย์ | `0.0 mA` | **PASS** |
| J3 | ค่าเดิม และ `VGS = −2 V` | คำนวณ Shockley เทียบโปรแกรม: `8 × (−2/−4 → 0.5)² = 2 mA` | `2.0 mA` | **PASS** |
| J4 | `VDD = 15 V, RD = 2 kΩ, RS = 1 kΩ, IDSS = 8 mA, VP = −4 V` | ค่า Q-point, `VGS = −ID·RS`, `VDS` และบริเวณทำงาน | `IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 9.000 V, VGS−VP = 2.000 V` → `VALID` | **PASS** |
| J5 | เปลี่ยนเฉพาะ `VDD = 6 V` จาก J4 | ใช้ Shockley ได้หรือไม่; ต้องเตือนถ้าไม่ผ่าน | Q-point เดิม แต่ `VDSQ = 0.000 V < 2.000 V` → `WARNING` | **PASS** |
| J6 | `VGS > 0` หรือ `VP ≥ 0` หรือ `IDSS ≤ 0` หรือค่าไม่เป็นจำนวน | Input Validation / Model Limit และข้อความ error | `ValueError` (ไม่แสดงผลว่า success) | **PASS** |

ข้อ J1–J3 ตรวจ **Transfer Model** ส่วน J4–J5 ตรวจ **Self-Bias และ Operating Region**; J6 ตรวจขีดจำกัดของแบบจำลอง
การเลือก root ใน J4: รากที่ได้คือ `2 mA` และ `8 mA` — `8 mA` ให้ `VGS = −8 V < VP` จึงปฏิเสธ เหลือ `2 mA` ที่อยู่ในช่วง `[VP, 0]`

ชุดทดสอบอัตโนมัติ: `python -m unittest discover -s tests -v` → **14/14 ผ่าน**

## โครงสร้างไฟล์

```text
jfet-analyzer/
├── README.md
├── src/
│   ├── __init__.py
│   ├── jfet_model.py    # กระแส Shockley + ชุดข้อมูลกราฟ + ตรวจสอบค่าเข้า
│   ├── self_bias.py     # หา Q-point ด้วย bisection + ตรวจบริเวณทำงาน
│   └── cli.py           # คำสั่ง argparse และการแสดงผล
├── tests/
│   ├── test_jfet_model.py
│   ├── test_self_bias.py
│   └── test_regressions.py
├── docs/
│   ├── ideas.md         # ความคิดก่อน AI + การทบทวนโดย AI
│   ├── design.md        # ข้อกำหนด เกณฑ์การยอมรับ และผังข้อมูล
│   ├── validation.md    # เปรียบเทียบผลคำนวณกับโปรแกรม (J1–J7)
│   └── superpowers/
│       └── plans/       # แผนการพัฒนา
└── outputs/
    └── transfer_curve.png
```

## หลักฐานการส่งงาน

- Repository: https://github.com/B6836696-hub/jfet-analyzer
- Commit SHA ล่าสุด (ใช้ส่ง Moodle): รันคำสั่ง `git rev-parse HEAD` ในโฟลเดอร์โปรเจกต์ (หรือดูที่หน้า Repository บน GitHub)
- ทดสอบความสามารถในการทำซ้ำ: `git clone` แล้วรันคำสั่งข้างต้นจากโฟลเดอร์ใหม่ → 14/14 tests ผ่าน, กราฟและ Q-point ตรงกัน (รายละเอียดใน `docs/validation.md`)
- ตารางหลักฐานตรงตาม Rubric ทั้ง 5 แถวอยู่ใน `docs/validation.md`

## หมายเหตุ

นี่เป็น **แบบจำลองกระแสตรงสำหรับการเรียนการสอนแบบอุดมคติ** ไม่ใช่การรับรองประสิทธิภาพของอุปกรณ์จริงในทุกบริเวณการทำงาน
