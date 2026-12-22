# เครื่องมือวิเคราะห์ FET Bias & Q-Point — Lab 05 + Lab 06 (ENG29 2121)

Repository นี้เริ่มจาก **Lab 05** (โปรแกรม Python คำนวณ JFET Transfer + Self-Bias) และต่อยอดใน **Lab 06** เป็น **Web UI** สำหรับวิเคราะห์จุดทำงาน DC ของ FET ทั้งสามตระกูล **JFET, d-MOSFET, e-MOSFET** ครบ 9 กรณี **EE01–EE09** และ 4 วิธีไบอัส (Fixed, Self, Voltage-Divider, Drain-to-Gate Feedback) พร้อมกราฟ Transfer × Bias Line และ DC Drain Load Line

## เริ่มใช้งาน Web UI (Lab 06)

```bash
python -m src.web_app --port 8000
# เปิดเบราว์เซอร์ที่ http://127.0.0.1:8000
```

ไม่ต้องติดตั้ง Framework เพิ่ม (ใช้ Python Standard Library + HTML/CSS/JS ล้วน) เลือกรหัส EE01–EE09 ปรับพารามิเตอร์แล้วระบบคำนวณ `IDQ, VGSQ, VDSQ, VG, VS, VD` พร้อม `VALID / CUTOFF / WARNING / INVALID` และอัปเดต Schematic + กราฟทั้งสองทันที

![หน้าจอ Web UI กรณี EE02 — JFET Self-Bias พร้อม Schematic, Transfer×Bias Line และ Drain Load Line](outputs/lab06_ui_ee02.jpeg)

*ภาพที่ 0 · ตัวอย่างผลจริงจาก Web UI กรณี EE02: `IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 9.000 V, VALID`; จุด Q ปรากฏตรงจุดตัดของเส้น Transfer กับ Bias Line และบนเส้น Drain Load Line*

หลักฐานการตรวจสอบครบทั้ง 9 กรณี สมการ 3 ตระกูล Sensitivity และ Model Limits อยู่ใน [`docs/lab06_validation.md`](docs/lab06_validation.md)
แบบออกแบบระบบ Web อยู่ใน [`docs/lab06_design.md`](docs/lab06_design.md)

## ครอบคลุม FET สามชนิด และวงจรไบอัสสี่รูปแบบที่เรียน

ขอบเขตครอบคลุม **N-channel DC Bias** สำหรับ FET ทั้งสามตระกูล โดยใช้ Fixed Bias, Self-Bias, Voltage-Divider Bias และ Feedback Bias ตามความเหมาะสมกับหลักการทำงานของแต่ละชนิด (ไม่บังคับให้ใช้ทั้งสี่แบบกับอุปกรณ์ทุกตัว)

| รหัส | ชนิด FET | รูปแบบวงจร | ลักษณะสำคัญที่ระบบสื่อความหมาย |
|---|---|---|---|
| EE01 | JFET | Fixed Bias | กำหนด `VGS` จาก Gate Bias ที่เหมาะสม |
| EE02 | JFET | Self-Bias | `VGS` ขึ้นกับ `ID` และ `RS` |
| EE03 | JFET | Voltage-Divider Bias | Gate Voltage จาก `R1`, `R2` ร่วมกับ `RS` |
| EE04 | d-MOSFET | Fixed Bias | ศึกษาทั้งกรณี `VGS` ลบ/ศูนย์/บวกตามขอบเขตโมเดล |
| EE05 | d-MOSFET | Self-Bias | Source Resistor Feedback กำหนดจุดทำงาน |
| EE06 | d-MOSFET | Voltage-Divider Bias | แรงดัน Gate และ Source ร่วมกันกำหนด `VGS` |
| EE07 | e-MOSFET | Fixed Bias | Gate Bias ต้องสัมพันธ์กับ Threshold `VT` |
| EE08 | e-MOSFET | Voltage-Divider Bias | แรงดัน Gate สูงพอเปิดอุปกรณ์และสัมพันธ์กับ `RS` ถ้ามี |
| EE09 | e-MOSFET | Feedback Bias | Drain-to-Gate Feedback ทำให้ `VGS` สัมพันธ์กับกระแส Drain |

> การตีความวงจร: Self-Bias หมายถึง Gate อ้างกราวด์และใช้ `RS`; Feedback Bias หมายถึง **Drain-to-Gate Feedback** ตามตัวอย่าง e-MOSFET ที่เรียน ไม่ใช่นำสองคำมาใช้แทนกัน

## ชุดค่าทางวิศวกรรมสำหรับตรวจความถูกต้อง

ใช้ชุดค่าต่อไปนี้สาธิตอย่างน้อย **หนึ่งกรณีต่อชนิด FET** และเปรียบเทียบผลกับสมการที่เรียนมา ค่าตั้งต้นทั้งหมดใช้หน่วย **V, kΩ, mA** และ e-MOSFET ใช้ **K ใน mA/V²**

| Case | วงจร | ค่าทดลองที่กำหนด | สิ่งที่ควรตรวจ |
|---|---|---|---|
| EE02 | JFET Self-Bias | `VDD=15; RD=2; RS=1; IDSS=8; VP=−4` | เส้น Shockley ตัด Bias Line, ค่า Q และ Drain Load Line สัมพันธ์กัน |
| EE03 | JFET Voltage Divider | `VDD=15; RD=1; RS=1; IDSS=8; VP=−4; R1=400; R2=100` | `VG` จาก Divider ไม่เท่ากับ `VGS` ของ Q; เลือก Physical Root ถูกต้อง |
| EE04 | d-MOSFET Fixed | `VDD=15; RD=0.5; RS=0; IDSS=8; VP=−4; VG=+1` | d-MOSFET สามารถทำงานเมื่อ `VGS` บวกภายใต้แบบจำลองที่ใช้ |
| EE06 | d-MOSFET Voltage Divider | `VDD=15; RD=0.5; RS=0.2; IDSS=8; VP=−4; R1=400; R2=100` | ผลคำนวณจาก Divider/Source Voltage และ Region |
| EE07 | e-MOSFET Fixed | `VDD=15; RD=2; RS=0; VT=2; K=1; VG=+4` | Square-law พร้อม Threshold; ลด `VG` ต่ำกว่า `VT` แล้วเป็น Cutoff |
| EE08 | e-MOSFET Divider | `VDD=15; RD=2; RS=0.5; VT=2; K=0.5; R1=200; R2=100` | สมการและ Q-point ต้องสอดคล้องกับ `VG` และ `RS` |
| EE09 | e-MOSFET Drain Feedback | `VDD=12; RD=2; RS=0; VT=2; K=1; Gate ต่อ Drain ผ่าน RG` | `VG≈VD` และได้จุด Q จาก Square-law ร่วมกับ Feedback Line |

**เพิ่มเติม:** EE01 JFET Fixed และ EE05 d-MOSFET Self-Bias ให้เลือกค่าจากตัวอย่างในวิชา หรือใช้ค่าที่เหมาะสมจาก EE02/EE04 พร้อมอธิบายการเลือกค่าอย่างถูกต้อง ในทางปฏิบัติระบบรองรับ **ทุกกรณี EE01–EE09** ไม่ใช่เพียงกรณีในตารางนี้

> **ข้อสังเกต:** หากปรับ `VDD` ของ EE02 ให้ต่ำจนผล Shockley ไม่ผ่าน Operating Region ต้องมีคำอธิบายว่าแบบจำลองนั้นไม่เพียงพอสำหรับยืนยัน Q-point จริง **ห้ามประกาศ `MODEL_VALID` โดยไม่ตรวจ Region** (ระบบแจ้ง `WARNING` แทน)

### ผลคำนวณจริงจากชุดค่าอ้างอิง (หน่วย mA / V)

ค่าด้านล่างคัดจากผลรัน `src/fet_core.py` (ไม่ใช่ค่าที่แต่งขึ้น) ครบทั้ง 9 กรณี รวม EE01 และ EE05 ที่กำหนดค่าเพิ่มจากคำแนะนำในใบงาน:

| Case | วงจร | IDQ (mA) | VGSQ (V) | VDSQ (V) | VG (V) | VS (V) | VD (V) | Status |
|---|---|---|---|---|---|---|---|---|
| EE01 | JFET Fixed (`VG=−1`) | 4.500 | −1.000 | 6.000 | −1.000 | 0.000 | 6.000 | **VALID** |
| EE02 | JFET Self-Bias | 2.000 | −2.000 | 9.000 | 0.000 | 2.000 | 11.000 | **VALID** |
| EE03 | JFET Divider | 4.127 | −1.127 | 6.746 | 3.000 | 4.127 | 10.873 | **VALID** |
| EE04 | d-MOSFET Fixed | 12.500 | +1.000 | 8.750 | +1.000 | 0.000 | 8.750 | **VALID** |
| EE05 | d-MOSFET Self-Bias (ค่าแบบ EE02) | 4.689 | −0.938 | 11.718 | 0.000 | 0.938 | 12.656 | **VALID** |
| EE06 | d-MOSFET Divider | 11.266 | +0.747 | 7.114 | 3.000 | 2.253 | 9.367 | **VALID** |
| EE07 | e-MOSFET Fixed | 4.000 | +4.000 | 7.000 | +4.000 | 0.000 | 7.000 | **VALID** |
| EE08 | e-MOSFET Divider | 2.000 | +4.000 | 10.000 | +5.000 | 1.000 | 11.000 | **VALID** |
| EE09 | e-MOSFET Drain Feedback | 4.000 | +4.000 | 4.000 | +4.000 | 0.000 | 4.000 | **VALID** |

ตัวอย่างการตรวจด้วยมือ: **EE02** `ID = 8(1 − ID/4)² = 2 mA` (ราก 8 mA ถูกตัดเพราะ `VGS=−8 V < VP`) → `VDS = 15 − 2×3 = 9 V ≥ VGS−VP = 2 V`; **EE08** `VG = 15×100/300 = 5 V`, `ID = 0.5(3 − 0.5ID)² = 2 mA` (ราก 18 mA ถูกตัดเพราะ `VGS=−4 V ≤ VT`) → `VDS = 10 V ≥ VGS−VT = 2 V`

ผลรันจริงของชุดค่านี้พร้อมการแทนค่าสมการครบ 3 ตระกูล Sensitivity และ Model Limits อยู่ใน [`docs/lab06_validation.md`](docs/lab06_validation.md)

---

## ส่วน Lab 05: เครื่องมือวิเคราะห์ JFET (CLI)

โปรแกรม Python ขนาดเล็กที่ตรวจสอบได้ง่าย สำหรับคำนวณ **ลักษณะสมบัติถ่ายโอนกระแสตรง (DC transfer characteristic)** และ **จุดทำงานแบบ self-bias กระแสตรง** ของ JFET ช่องนชนิดหนึ่ง (N-channel) ตามแบบจำลอง Shockley แบบอุดมคติที่ใช้ในใบงาน

## กราฟลักษณะสมบัติถ่ายโอน

![ลักษณะสมบัติถ่ายโอนของ N-channel JFET — ID (mA) เทียบ VGS (V)](outputs/transfer_curve.png)

*ภาพที่ 1 · กราฟที่สร้างจากคำสั่ง `python -m src.cli transfer --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --plot` — แกน x คือ `VGS (V)`, แกน y คือ `ID (mA)` จุดสีเขียวคือค่าจากสมการ Shockley ในช่วง `−4 V ≤ VGS ≤ 0 V` และ **จุดสีส้มคือจุด Q แบบ self-bias** ที่ `VGSQ = −2 V, IDQ = 2 mA` พร้อมเส้นประนำทาง*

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

ถ้าต้องการให้ **แสดงจุด Q บนกราฟด้วย** ให้ส่งค่าสำหรับ self-bias เพิ่ม (`--vdd --rd --rs` ต้องใส่พร้อมกัน):

```bash
python -m src.cli transfer --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --plot
# Q-point: IDQ = 2.000 mA, VGSQ = -2.000 V
# Status: VALID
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

### การแทนค่าในสมการ (Transfer J1–J3 + Self-Bias J4)

**Transfer — J1:** `VGS = 0 V`

```text
1 − VGS/VP = 1 − 0/(−4) = 1
ID = IDSS × (1)² = 8 mA  →  ID = IDSS ✓ (observed 8.0 mA)
```

**Transfer — J2:** `VGS = VP = −4 V` (และ `VGS = −5 V`)

```text
เงื่อนไข VGS ≤ VP → เป็น cutoff ให้ ID ≈ 0
ไม่นำสมการกำลังสองไปใช้นอกช่วง ✓ (observed 0.0 mA ทั้งสองกรณี)
```

**Transfer — J3:** กำหนด `IDSS = 8 mA`, `VP = −4 V`, `VGS = −2 V`

```text
1 − VGS/VP = 1 − (−2)/(−4) = 1 − 0.5 = 0.5
ID = 8 × (0.5)² = 8 × 0.25 = 2 mA
```

โปรแกรมให้ `2.0 mA` → ตรงกัน ✓

**Self-Bias — J4:** กำหนด `VDD = 15 V`, `RD = 2 kΩ`, `RS = 1 kΩ`, `IDSS = 8 mA`, `VP = −4 V`
(ใช้ mA × kΩ = V ดังนั้น `VGS = −ID·RS = −ID`)

```text
ID = 8(1 − VGS/−4)² = 8(1 − ID/4)² = 8 − 4ID + 0.5ID²
0.5ID² − 5ID + 8 = 0   →   ID² − 10ID + 16 = 0
ID = (10 ± 6)/2        →   ID = 2 mA หรือ ID = 8 mA

รากที่ 8 mA  →  VGS = −8 V  <  VP (−4 V)  →  ปฏิเสธ (อยู่นอกช่วง VP ≤ VGS ≤ 0)
รากที่ 2 mA  →  VGS = −2 V  อยู่ใน [−4, 0]  →  เป็นรากทางฟิสิกส์ ✓

VDS = VDD − ID(RD + RS) = 15 − 2×(2 + 1) = 9 V
VGS − VP = −2 − (−4) = 2 V  →  9 V ≥ 2 V  →  VALID ✓
```

โปรแกรมให้ `IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 9.000 V, Status: VALID` → ตรงกัน ✓

**การเลือกรากที่ถูกต้อง:** โปรแกรมไม่แก้สมการกำลังสองแล้วเดาเอา แต่ใช้ bisection บน `VGS ∈ [VP, 0]` ซึ่ง `g(VGS) = ID(VGS) + VGS/RS` มีค่าติดลบที่ `VGS = VP` และค่าบวกที่ `VGS = 0` และเพิ่มขึ้นทิศทางเดียว → มีรากเดียวคือ `VGS = −2 V` รากอีกตัว (`VGS = −8 V`) อยู่นอกช่วงไปโดยอัตโนมัติ

**Self-Bias — J5 (Physical Region):** เปลี่ยนเฉพาะ `VDD = 6 V` (ค่าอื่นเหมือน J4)

```text
สมการ self-bias ไม่ขึ้นกับ VDD → Q-point เดิม: IDQ = 2 mA, VGSQ = −2 V
VDS = VDD − ID(RD + RS) = 6 − 2×(2 + 1) = 0 V
VGS − VP = −2 − (−4) = 2 V
0 V < 2 V  →  เงื่อนไข VDS ≥ VGS − VP ไม่ผ่าน
→ อุปกรณ์ไม่ได้อยู่ในบริเวณ pinch-off/saturation
→ แบบจำลอง Shockley ใช้ไม่ได้ ต้องแจ้ง WARNING แทนการอ้างว่าผลถูกต้อง
```

โปรแกรมให้ `IDQ = 2.000 mA, VGSQ = −2.000 V, VDSQ = 0.000 V, Status: WARNING` → ตรงกัน ✓

ชุดทดสอบอัตโนมัติ: `python -m unittest discover -s tests -v` → **41/41 ผ่าน**

## โครงสร้างไฟล์

```text
jfet-analyzer/
├── README.md
├── src/
│   ├── __init__.py
│   ├── jfet_model.py    # กระแส Shockley + ชุดข้อมูลกราฟ + ตรวจสอบค่าเข้า
│   ├── self_bias.py     # หา Q-point ด้วย bisection + ตรวจบริเวณทำงาน
│   ├── cli.py           # คำสั่ง argparse และการแสดงผล (Lab 05)
│   ├── fet_core.py      # engine ฟิสิกส์ 9 กรณี EE01–EE09 (Lab 06)
│   └── web_app.py       # HTTP server + /api/cases + /api/analyze (Lab 06)
├── web/
│   ├── index.html       # หน้า Web UI (Lab 06)
│   ├── style.css
│   └── app.js           # Schematic + กราฟ SVG + ปรับค่าสด
├── tests/
│   ├── test_jfet_model.py
│   ├── test_self_bias.py
│   ├── test_regressions.py
│   ├── test_cli_qpoint.py
│   ├── test_fet_core.py # 9 กรณี + root/region/cutoff/sensitivity
│   └── test_web_app.py  # HTTP API smoke test
├── docs/
│   ├── ideas.md         # ความคิดก่อน AI + การทบทวนโดย AI (Lab 05)
│   ├── design.md        # ข้อกำหนด เกณฑ์การยอมรับ และผังข้อมูล (Lab 05)
│   ├── validation.md    # เปรียบเทียบผลคำนวณกับโปรแกรม (J1–J8)
│   ├── lab06_design.md  # แบบออกแบบ Web UI Lab 06
│   ├── lab06_validation.md  # หลักฐานวิศวกรรม EE01–EE09 + 5 คำถามสรุป
│   └── superpowers/
│       └── plans/       # แผนการพัฒนา
└── outputs/
    ├── transfer_curve.png
    └── lab06_ui_ee02.jpeg
```

## หลักฐานการส่งงาน

- Repository: https://github.com/B6836696-hub/jfet-analyzer
- Commit SHA ล่าสุด (ใช้ส่ง Moodle): รันคำสั่ง `git rev-parse HEAD` ในโฟลเดอร์โปรเจกต์ (หรือดูที่หน้า Repository บน GitHub)
- ทดสอบความสามารถในการทำซ้ำ: `git clone` แล้วรันคำสั่งข้างต้นจากโฟลเดอร์ใหม่ → 41/41 tests ผ่าน, กราฟและ Q-point ตรงกัน (รายละเอียดใน `docs/validation.md`)
- ตารางหลักฐานตรงตาม Rubric ทั้ง 5 แถวอยู่ใน `docs/validation.md`

## หมายเหตุ

นี่เป็น **แบบจำลองกระแสตรงสำหรับการเรียนการสอนแบบอุดมคติ** ไม่ใช่การรับรองประสิทธิภาพของอุปกรณ์จริงในทุกบริเวณการทำงาน
