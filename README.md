# เครื่องมือวิเคราะห์ JFET — Lab 05 (ENG29 2121)

โปรแกรม Python ขนาดเล็กที่ตรวจสอบได้ง่าย สำหรับคำนวณ **ลักษณะสมบัติถ่ายโอนกระแสตรง (DC transfer characteristic)** และ **จุดทำงานแบบ self-bias กระแสตรง** ของ JFET ช่องนชนิดหนึ่ง (N-channel) ตามแบบจำลอง Shockley แบบอุดมคติที่ใช้ในใบงาน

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
│   ├── validation.md    # เปรียบเทียบผลคำนวณกับโปรแกรม (J1–J6)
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
