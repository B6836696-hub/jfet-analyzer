# เอกสารตรวจสอบผล — Lab 05

ค่า **Observed** ด้านล่างคัดลอกมาจากการรันโปรแกรมจริงเมื่อ 2026-12-15 ไม่ใช่ค่าที่ได้จากการคาดเดาตามสมการ คำสั่งที่ใช้:

```bash
python -m src.cli transfer --idss 8 --vp -4 --plot
python -m src.cli self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
python -m src.cli self-bias --vdd 6  --rd 2 --rs 1 --idss 8 --vp -4
python -c "from src.jfet_model import transfer_current as f; print(f(8,-4,0), f(8,-4,-4), f(8,-4,-5), f(8,-4,-2))"
python -m unittest discover -s tests -v
```

## ผลการตรวจสอบ (J1–J6)

| กรณี | อินพุต / เงื่อนไข | Expected | Observed | PASS/FAIL |
|---|---|---|---|---|
| J1 | `IDSS=8 mA, VP=−4 V, VGS=0 V` | `ID = IDSS = 8 mA` | `8.0` | **PASS** |
| J2 | `IDSS=8 mA, VP=−4 V, VGS=−4 V` (cutoff) | `ID ≈ 0 mA` | `0.0` | **PASS** |
| J2b | ค่าเดิม แต่ `VGS=−5 V` (ต่ำกว่า VP) | `ID ≈ 0 mA` และไม่ใช้สมการกำลังสองนอกช่วง | `0.0` | **PASS** |
| J3 | `IDSS=8 mA, VP=−4 V, VGS=−2 V` | `ID = 2 mA` | `2.0` | **PASS** |
| J4 | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=−4 V` | `IDQ=2 mA, VGSQ=−2 V, VDSQ=9 V`, `VGS=−ID·RS`, `VDS≥VGS−VP=2 V`, VALID | `IDQ=2.000 mA, VGSQ=−2.000 V, VDSQ=9.000 V, VGS−VP=2.000 V, Status: VALID` | **PASS** |
| J5 | ค่าเดิมกับ J4 แต่เปลี่ยน `VDD=6 V` | Q-point เดิม แต่ `VDS=0 V < 2 V` → ต้องเตือน ไม่ใช่อ้างว่าสำเร็จ | `IDQ=2.000 mA, VGSQ=−2.000 V, VDSQ=0.000 V, Status: WARNING` พร้อมข้อความ `WARNING: VDS < VGS - VP; Shockley saturation model not applicable (device is not in pinch-off/saturation).` | **PASS** |
| J6a | `VGS=0.5 V > 0` | ปฏิเสธว่าเป็นค่าที่ไม่ถูกต้อง | `ValueError: VGS > 0 is outside this lab's model scope (got 0.5 V)` | **PASS** |
| J6b | `VP=0 V` (JFET ช่องนต้องมี `VP<0`) | ปฏิเสธ | `ValueError: VP must be negative for an N-channel JFET (got 0 V)` | **PASS** |
| J6c | `IDSS=0 mA` | ปฏิเสธ | `ValueError: IDSS must be positive (got 0 mA)` | **PASS** |
| J6d | ค่าเข้าไม่ใช่จำนวนเช่น `--vdd nan` | ปฏิเสธ ห้ามพิมพ์ผล `nan` ที่ดูเหมือนถูกต้อง | `ValueError: VDD, RD, RS, IDSS and VP must be finite numbers` | **PASS** |
| J7 | เปลี่ยนเฉพาะ `IDSS` จาก 8 เป็น 5 mA (`VP=−4 V, VGS=0`) (Step 5) | กราฟต้องเปลี่ยนจริง: แถวสุดท้าย `ID=5.000 mA` | `0.000 | 5.000` (เทียบกับ `IDSS=8` → `0.000 | 8.000`) | **PASS** |
| J8 | `transfer --idss 8 --vp -4 --vdd 15 --rd 2 --rs 1 --plot` | แสดงจุด Q บนกราฟตรง `(VGSQ, IDQ) = (−2 V, 2 mA)` | พิมพ์ `Q-point: IDQ = 2.000 mA, VGSQ = -2.000 V` และ `Status: VALID`; ไฟล์ภาพเปลี่ยนจาก 48547 เป็น 53018 ไบต์ | **PASS** |

ชุดทดสอบอัตโนมัติ: `python -m unittest discover -s tests -v` → **17 การทดสอบ ผ่านทั้งหมด (OK)**

## การคำนวณด้วยมือ — กรณีถ่ายโอน 1 กรณี (J3)

กำหนด `IDSS = 8 mA`, `VP = −4 V`, `VGS = −2 V`:

```
1 − VGS/VP = 1 − (−2)/(−4) = 1 − 0.5 = 0.5
ID = 8 × (0.5)² = 8 × 0.25 = 2 mA
```

โปรแกรมให้ผล `2.0 mA` → ตรงกัน

## การคำนวณด้วยมือ — กรณี self-bias 1 กรณี (J4) และการเลือกราก

จาก `VGS = −ID·RS = −ID` (RS = 1 kΩ, ID เป็น mA) แทนลงในสมการ Shockley:

```
ID = 8(1 − VGS/−4)² = 8(1 − ID/4)²
   = 8 − 4ID + 0.5ID²
0.5ID² − 5ID + 8 = 0  →  ID² − 10ID + 16 = 0
ID = (10 ± 6)/2  →  ID = 2 mA หรือ ID = 8 mA
```

**การเลือกรากที่เป็นไปได้ทางฟิสิกส์:**
- `ID = 8 mA` → `VGS = −8 V` ซึ่ง **ต่ำกว่า VP (−4 V)** → อยู่นอกช่วง `VP ≤ VGS ≤ 0` จึงเป็นรากพีชคณิตในบริเวณ cutoff ต้องปฏิเสธ
- `ID = 2 mA` → `VGS = −2 V` อยู่ในช่วง `[−4, 0]` → **เป็นรากทางฟิสิกส์** ที่จะใช้

จากนั้น `VDS = VDD − ID(RD + RS) = 15 − 2×(2 + 1) = 9 V`
ตรวจ saturation: `VGS − VP = −2 − (−4) = 2 V`; `9 V ≥ 2 V` → VALID ✓

โปรแกรมให้ผล `IDQ=2.000 mA, VGSQ=−2.000 V, VDSQ=9.000 V, Status: VALID` → ตรงกัน ตัวแก้หาตำแหน่งรากด้วย bisection บน `VGS ∈ [VP, 0]` ซึ่ง `g(VGS) = ID(VGS) + VGS/RS` มีทิศทางเพิ่มขึ้นเพียงทิศทางเดียว จึงตัดรากที่ `VGS = −8 V` ออกโดยสร้างขึ้นมาตั้งแต่ต้น ไม่ใช่กรองภายหลัง

สำหรับ J5 (`VDD = 6 V`): `VDS = 6 − 2×3 = 0 V < 2 V` แสดงว่าอุปกรณ์ไม่ได้อยู่ในบริเวณ pinch-off/saturation แบบจำลอง Shockley จึงใช้ไม่ได้ โปรแกรมรายงาน **WARNING** แทนการนำเสนอตัวเลขว่าเป็น Q-point ที่ถูกต้อง ✓

## หมายเหตุเพิ่มเติม

- หน่วย: mA × kΩ = V ไม่มีการนำหน่วยคนละชุดมาคูณกันโดยตรง
- หลักฐานกราฟ: `outputs/transfer_curve.png` มีแกนแสดงผลเป็น `V_GS (V)` และ `I_D (mA)` (เขียนแบบมีหัวตอนล่างด้วย matplotlib mathtext) มีเส้นตาราง และสร้างจากตาราง 41 จุด (−4.0 → 0.0 V)
- ไม่นำภาพที่ AI วาดมาแทนผลคำนวณ ทุกค่า Observed ด้านบนมาจากคำสั่งรันจริงที่แสดงไว้ด้านบนสุดของเอกสาร

## การตรวจความสามารถในการทำซ้ำจากการ clone ใหม่ (Reproducibility)

ทำการทดสอบจากศูนย์ด้วยคำสั่งจริง:

```bash
git clone https://github.com/B6836696-hub/jfet-analyzer.git
cd jfet-analyzer
python -m unittest discover -s tests -v
python -m src.cli transfer --idss 8 --vp -4 --plot
python -m src.cli self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
python -m src.cli self-bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

ผลที่สังเกตจาก clone ใหม่ (Commit `e7cc98ae37eb6280771d5da88fc2111f50eaa97e`):

| รายการ | ผลที่ได้ | PASS/FAIL |
|---|---|---|
| `git clone` สำเร็จ ได้โฟลเดอร์ครบ `docs/ src/ tests/ outputs/ README.md` | ครบทุกโฟลเดอร์ | **PASS** |
| `python -m unittest discover -s tests -v` | `Ran 17 tests ... OK` | **PASS** |
| `python -m src.cli transfer --idss 8 --vp -4 --plot` | ตาราง `VGS (V) | ID (mA)` เริ่ม −4.000/0.000 สิ้นสุด 0.000/8.000; สร้าง `outputs/transfer_curve.png` ขนาด 48547 ไบต์ | **PASS** |
| `python -m src.cli self-bias ... --vdd 15 ...` | `IDQ=2.000 mA, VGSQ=−2.000 V, VGS−VP=2.000 V, Status: VALID` | **PASS** |
| `python -m src.cli self-bias ... --vdd 6 ...` | Q-point เดิม, `Status: WARNING` พร้อมข้อความเตือน | **PASS** |

## ตารางหลักฐานตรงตาม Rubric

| เกณฑ์ที่ให้คะแนน | คะแนน | หลักฐานใน repo |
|---|---|---|
| Individual Brainstorm + Scope/Requirements | 2 | `docs/ideas.md` (Before AI → AI Review) + `docs/design.md` ข้อ 2–5 (FR 3+, NFR 2+, Acceptance 4+) |
| Architecture / Data Contract | 2 | `docs/design.md` ข้อ 6 (Diagram Mermaid) + ข้อ 7 (ตาราง Data Contract พร้อมหน่วย) |
| Working Python Transfer + Self-Bias | 3 | `src/jfet_model.py`, `src/self_bias.py`, `src/cli.py`, `outputs/transfer_curve.png`, `tests/` (17 tests) |
| Engineering Verification | 2 | `docs/validation.md` ตาราง J1–J6, สมการอ้างอิง 2 กรณี, ตรวจ Physical Region ใน J5 |
| GitHub / README / Reproducibility | 1 | Repository `B6836696-hub/jfet-analyzer`, `README.md`, ผล clone ใหม่ด้านบน |
