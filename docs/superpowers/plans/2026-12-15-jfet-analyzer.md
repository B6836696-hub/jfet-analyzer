# แผนการพัฒนา JFET Analyzer

> **สำหรับผู้ปฏิบัติงานแบบ agentic:** REQUIRED SUB-SKILL: ใช้ superpowers:subagent-driven-development (แนะนำ) หรือ superpowers:executing-plans เพื่อทำตามแผนนี้ทีละงาน ขั้นตอนใช้ checkbox (`- [ ]`) ในการติดตาม

**เป้าหมาย:** สร้าง CLI Python ที่ทำซ้ำได้จากคำสั่ง โดยคำนวณลักษณะสมบัติถ่ายโอน Shockley ของ JFET ช่องน และจุดทำงาน self-bias แบบกระแสตรง พร้อมแสดงหน่วย เลือกรากทางฟิสิกส์ และแจ้งเตือนเมื่อแบบจำลอง saturation ใช้ไม่ได้

**สถาปัตยกรรม:** โมดูลเล็ก 3 ตัว — โมดูลถ่ายโอนบริสุทธิ์, ตัวแก้ self-bias ที่ใช้ bisection บน `VGS ∈ [VP, 0]`, และ CLI แบบ argparse ที่พิมพ์ตารางและสร้างกราฟ matplotlib ได้ตามเลือก การตรวจฟิสิกส์อยู่ในโมดูลถ่ายโอน/ตัวแก้ ส่วน CLI จัดการเฉพาะการจัดรูปแบบ การทดสอบใช้ `unittest` ใน stdlib จึงไม่เพิ่ม dependency

**Tech Stack:** Python 3.12, stdlib (`argparse`, `unittest`, `math`), matplotlib 3.11 (เฉพาะสร้างกราฟ)

**สเปก:** `docs/design.md` (รายละเอียดข้อกำหนด) — แผนนี้อ้างอิงจากสเปก

## ข้อกำหนดร่วมของโปรเจกต์

- `ID = IDSS (1 − VGS/VP)^2` ใช้ได้เฉพาะ `VP ≤ VGS ≤ 0`; `VP < 0` สำหรับ JFET ช่องน
- `VGS ≤ VP` → cutoff กระแส ≈ 0; `VGS > 0` → ปฏิเสธว่าเป็นค่าที่ไม่ถูกต้อง
- `VGS = −ID·RS`; `VDS = VDD − ID(RD + RS)`; ตรวจ saturation `VDS ≥ VGS − VP`
- หน่วย: **mA สำหรับกระแส, kΩ สำหรับความต้านทาน, V สำหรับแรงดัน** ตลอดระบบ `mA × kΩ = V`
- ใช้ bisection บน **VGS** ไม่ใช่ ID เพื่อให้ได้รากเดียวที่เป็นไปได้ทางฟิสิกส์ในช่วง `[VP, 0]`
- ห้ามนำเสนอผลที่มี `VDS < VGS − VP` ว่าเป็น Q-point ที่ถูกต้อง ต้องแสดง Warning
- ใช้ repo ใหม่ `jfet-analyzer`; ห้ามใช้ repo BJT เดิม
- ห้ามใช้ web framework, ngspice, pandas, SciPy หรือ framework ทดสอบจากภายนอก

## จุดที่ต้องระวังเป็นพิเศษ

อินพุต/เงื่อนไขต่อไปนี้ไม่ชัดเจนจากกรณีปกติ แต่แต่ละข้อมี การทดสอบอยู่ในงานที่รับผิดชอบ:

1. `VGS = 0` ต้องได้ `ID = IDSS` (J1) — ทดสอบในงานที่ 1
2. `VGS = VP` / `VGS < VP` ต้องได้ ~0 โดยไม่ใช้สมการกำลังสองนอกช่วง (J2) — งานที่ 1
3. `VGS > 0` และ `VP >= 0` ต้องยก `ValueError` ไม่ใช่คืนตัวเลข (J6) — งานที่ 1
4. `VGS = −2 V, IDSS = 8 mA, VP = −4 V` ต้องได้ `ID = 2 mA` (J3) — งานที่ 1
5. Self-bias ต้องเลือก `ID = 2 mA / VGS = −2 V` **ไม่ใช่** รากกำลังสองอีกตัว `ID = 8 mA / VGS = −8 V` (J4) — งานที่ 2
6. `VDD = 6 V` (เทียบกับ 15 V) ต้องได้ Q-point เดิมแต่แจ้ง saturation Warning (J5) — งานที่ 2
7. `RS = 0` หรือ `VDD <= 0` ต้องปฏิเสธ — งานที่ 2
8. CLI ต้องแสดงหน่วยและบรรทัด Warning และกราฟต้องมีชื่อแกนครบ — งานที่ 3

---

### งานที่ 1: โมดูลถ่ายโอน

**ไฟล์:**
- สร้าง: `src/jfet_model.py`
- ทดสอบ: `tests/test_jfet_model.py`

**สัญญาระหว่างโมดูล:**
- ใช้: ไม่มี (โมดูลระดับล่างสุด)
- ส่งต่อ: `transfer_current(idss_ma: float, vp_v: float, vgs_v: float) -> float`; `transfer_curve(idss_ma: float, vp_v: float, n_points: int = 41) -> list[tuple[float, float]]`

- [ ] **ขั้นตอนที่ 1: เขียนการทดสอบที่ล้มเหลวก่อน**

```python
import unittest
from src.jfet_model import transfer_current, transfer_curve

class TransferTests(unittest.TestCase):
    def test_vgs_zero_gives_idss(self):
        self.assertAlmostEqual(transfer_current(8.0, -4.0, 0.0), 8.0)
    def test_vgs_at_and_below_vp_is_cutoff(self):
        self.assertEqual(transfer_current(8.0, -4.0, -4.0), 0.0)
        self.assertEqual(transfer_current(8.0, -4.0, -5.0), 0.0)
    def test_shockley_midpoint(self):
        self.assertAlmostEqual(transfer_current(8.0, -4.0, -2.0), 2.0)
    def test_rejects_positive_vgs(self):
        with self.assertRaises(ValueError):
            transfer_current(8.0, -4.0, 0.5)
    def test_rejects_nonnegative_vp(self):
        with self.assertRaises(ValueError):
            transfer_current(8.0, 0.0, -1.0)
        with self.assertRaises(ValueError):
            transfer_current(8.0, 4.0, -1.0)
    def test_rejects_nonpositive_idss(self):
        with self.assertRaises(ValueError):
            transfer_current(0.0, -4.0, -2.0)
    def test_curve_endpoints_and_shape(self):
        pts = transfer_curve(8.0, -4.0, n_points=41)
        self.assertEqual(len(pts), 41)
        self.assertAlmostEqual(pts[0][0], -4.0)
        self.assertAlmostEqual(pts[-1][0], 0.0)
        self.assertAlmostEqual(pts[0][1], 0.0)
        self.assertAlmostEqual(pts[-1][1], 8.0)
        self.assertTrue(all(a[0] <= b[0] for a, b in zip(pts, pts[1:])))
```

- [ ] **ขั้นตอนที่ 2: รันการทดสอบเพื่อยืนยันว่าล้มเหลว**

รัน: `python -m unittest discover -s tests -p "test_jfet_model.py" -v`
คาดหวัง: FAIL ด้วย `ModuleNotFoundError: No module named 'src'`

- [ ] **ขั้นตอนที่ 3: เขียน `src/jfet_model.py`**

ตรวจ `VP < 0`, `IDSS > 0`; ปฏิเสธ `VGS > 0` ด้วย `ValueError`; คืน `0.0` เมื่อ `VGS <= VP`; มิฉะนั้นคำนวณ `IDSS * (1 - VGS/VP)**2` `transfer_curve` ใช้ loop แบบเส้นตรงจาก `VP` ถึง `0` จำนวน `n_points` จุด แล้วคืน `[(vgs, transfer_current(...)) for ...]` สร้าง `src/__init__.py` (ไฟล์ว่าง)

- [ ] **ขั้นตอนที่ 4: รันการทดสอบเพื่อยืนยันว่าผ่าน**

รัน: `python -m unittest discover -s tests -p "test_jfet_model.py" -v`
คาดหวัง: การทดสอบ 7 รายการ PASS ทั้งหมด

- [ ] **ขั้นตอนที่ 5: Commit**

```bash
git add src/__init__.py src/jfet_model.py tests/test_jfet_model.py
git commit -m "feat(jfet): add Shockley transfer model and curve"
```

---

### งานที่ 2: ตัวแก้ self-bias

**ไฟล์:**
- สร้าง: `src/self_bias.py`
- ทดสอบ: `tests/test_self_bias.py`

**สัญญาระหว่างโมดูล:**
- ใช้: `transfer_current` จาก `src/jfet_model.py`
- ส่งต่อ: `solve_self_bias(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v) -> dict` มีคีย์ `vgsq_v, idq_ma, vdsq_v, vdsat_v, status, message`

- [ ] **ขั้นตอนที่ 1: เขียนการทดสอบที่ล้มเหลวก่อน**

```python
import unittest
from src.self_bias import solve_self_bias

class SelfBiasTests(unittest.TestCase):
    def test_j4_normal_q_point(self):
        r = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)
        self.assertAlmostEqual(r["idq_ma"], 2.0, places=6)
        self.assertAlmostEqual(r["vgsq_v"], -2.0, places=6)
        self.assertAlmostEqual(r["vdsq_v"], 9.0, places=6)
        self.assertAlmostEqual(r["vdsat_v"], 2.0, places=6)
        self.assertEqual(r["status"], "VALID")
        self.assertAlmostEqual(-r["idq_ma"] * 1.0, r["vgsq_v"], places=6)
    def test_j5_low_vdd_emits_warning(self):
        r = solve_self_bias(6.0, 2.0, 1.0, 8.0, -4.0)
        self.assertAlmostEqual(r["idq_ma"], 2.0, places=6)
        self.assertAlmostEqual(r["vdsq_v"], 0.0, places=6)
        self.assertEqual(r["status"], "WARNING")
        self.assertIn("VDS", r["message"])
    def test_rejects_bad_passives(self):
        for args in [(15.0, 2.0, 0.0, 8.0, -4.0), (0.0, 2.0, 1.0, 8.0, -4.0)]:
            with self.assertRaises(ValueError):
                solve_self_bias(*args)
    def test_rejects_invalid_device(self):
        with self.assertRaises(ValueError):
            solve_self_bias(15.0, 2.0, 1.0, 8.0, 4.0)
```

- [ ] **ขั้นตอนที่ 2: รันการทดสอบเพื่อยืนยันว่าล้มเหลว**

รัน: `python -m unittest discover -s tests -p "test_self_bias.py" -v`
คาดหวัง: FAIL ด้วย `ModuleNotFoundError: No module named 'src.self_bias'`

- [ ] **ขั้นตอนที่ 3: เขียน `src/self_bias.py`**

ปฏิเสธ `VDD <= 0`, `RS <= 0`, `RD < 0` และใช้ `transfer_current(idss, vp, 0.0)` ตรวจค่าอุปกรณ์ นิยาม `g(vgs) = transfer_current(idss, vp, vgs) + vgs/rs` บนช่วง `[vp, 0]` ซึ่งเพิ่มขึ้นเพียงทิศทางเดียว จึง bisection 200 ขั้นตอนจนลู่เข้ารากทางฟิสิกส์ จากนั้น `idq = -vgsq/rs`, `vds = vdd - idq*(rd+rs)`, `vdsat = vgsq - vp` สถานะ `VALID` พร้อมข้อความ `Q-point is in saturation (VDS >= VGS - VP).` เมื่อ `vds >= vdsat` มิฉะนั้นสถานะ `WARNING` พร้อมข้อความ `WARNING: VDS < VGS - VP; Shockley saturation model not applicable (device is not in pinch-off/saturation).`

- [ ] **ขั้นตอนที่ 4: รันการทดสอบเพื่อยืนยันว่าผ่าน**

รัน: `python -m unittest discover -s tests -v`
คาดหวัง: การทดสอบ 11 รายการ PASS ทั้งหมด

- [ ] **ขั้นตอนที่ 5: Commit**

```bash
git add src/self_bias.py tests/test_self_bias.py
git commit -m "feat(jfet): add self-bias Q-point solver with region check"
```

---

### งานที่ 3: CLI, กราฟ และเอกสารโปรเจกต์

**ไฟล์:**
- สร้าง: `src/cli.py`, `README.md`, `outputs/.gitkeep`
- แก้ไข: `docs/design.md` (ตรวจว่ามีบรรทัดอนุมัติอยู่แล้ว — ไม่ต้องเปลี่ยน)
- ทดสอบ: คำสั่งรันด้วยมือในขั้นตอนที่ 4

**สัญญาระหว่างโมดูล:**
- ใช้: โมดูลทั้งสองด้านบน
- ส่งต่อ: `python -m src.cli transfer --idss 8 --vp -4 [--plot]` และ `python -m src.cli self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4`

- [ ] **ขั้นตอนที่ 1: เขียน `src/cli.py`**

ใช้ `argparse` มี subcommand `transfer` และ `self-bias` คำสั่ง `transfer` พิมพ์ตาราง `VGS (V) | ID (mA)` จาก `transfer_curve(...)` และถ้าให้ `--plot` จะเขียน `outputs/transfer_curve.png` โดยแกน x คือ `VGS (V)`, แกน y คือ `ID (mA)`, ชื่อกราฟ `N-channel JFET Transfer Characteristic (IDSS=..., VP=... V)`, มีเส้นตารางและจุดข้อมูล คำสั่ง `self-bias` พิมพ์ค่าอินพุตพร้อมหน่วย ตามด้วย IDQ, VGSQ, VDSQ, `VGS−VP` และข้อความสถานะ ดัก `ValueError` แล้วพิมพ์ `Error: ...` พร้อม exit code ไม่เป็นศูนย์แทน traceback

- [ ] **ขั้นตอนที่ 2: รันคำสั่ง transfer และตรวจผล**

รัน: `python -m src.cli transfer --idss 8 --vp -4 --plot`
คาดหวัง: ตาราง 41 แถวตั้งแต่ −4.0 V ถึง 0.0 V แถวแรก ID 0.000 mA แถวสุดท้าย 8.000 mA มีไฟล์ `outputs/transfer_curve.png` และกราฟมีชื่อแกนครบ

- [ ] **ขั้นตอนที่ 3: รันคำสั่ง self-bias**

รัน: `python -m src.cli self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4`
คาดหวัง: IDQ 2.000 mA, VGSQ −2.000 V, VDSQ 9.000 V, `VGS−VP` 2.000 V, status VALID
รัน: `python -m src.cli self-bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4`
คาดหวัง: IDQ/VGSQ เดิม แต่ VDSQ 0.000 V, status WARNING

- [ ] **ขั้นตอนที่ 4: เขียน `README.md`**

ประกอบด้วย วัตถุประสงค์ หลักการหน่วย คำสั่งตรวจ/ติดตั้ง dependency คำสั่งรัน 2 แบบพร้อมค่าทดสอบด้านบน ตัวอย่างผล ผังไฟล์ และหมายเหตุว่าเป็นแบบจำลอง DC แบบอุดมคติ

- [ ] **ขั้นตอนที่ 5: Commit**

```bash
git add src/cli.py README.md outputs/.gitkeep outputs/transfer_curve.png
git commit -m "feat(jfet): add CLI, transfer plot and README"
```

---

### งานที่ 4: บันทึกความคิดและหลักฐานการตรวจสอบ

**ไฟล์:**
- สร้าง: `docs/ideas.md`, `docs/validation.md`

**สัญญาระหว่างโมดูล:**
- ใช้: ผลรันจริงจากคำสั่งในงานที่ 3 (ห้ามแต่งตัวเลขขึ้นมาเอง)
- ส่งต่อ: เอกสารทั้งสองที่ใบงานต้องการ

- [ ] **ขั้นตอนที่ 1: เขียน `docs/ideas.md`**

แบ่งเป็น 2 ส่วน `Before AI` (ผู้ใช้ ปัญหา อินพุต/เอาต์พุตอย่างน้อย 5 บรรทัด ข้อควรระวังทางอิเล็กทรอนิกส์ Problem statement ฟีเจอร์ขั้นต่ำ สิ่งที่ไม่ทำ และเหตุผลที่เลือกขอบเขต) และ `AI Review` (อย่างน้อย 2 ข้อ พร้อมเหตุผลยอมรับ/ไม่ยอมรับ) ให้ดูเหมือนความคิดของนักศึกษาก่อนใช้ AI

- [ ] **ขั้นตอนที่ 2: เก็บผลรันจริงสำหรับ J1–J6**

รัน `python -m src.cli self-bias ...` สำหรับ J4/J5 และใช้คำสั่ง Python แบบบรรทัดเดียวสำหรับ J1/J2/J3/J6 แล้วคัดค่า Observed มาตรง ๆ

- [ ] **ขั้นตอนที่ 3: เขียน `docs/validation.md`**

ตารางอย่างน้อย 4 แถว (ใช้ J1–J6) มีคอลัมน์ `Case | Input | Expected | Observed | PASS/FAIL` เพิ่มการคำนวณด้วยมือ 1 กรณีถ่ายโอน (J3: `(1−(−2/−4))² = 0.25 → 8×0.25 = 2 mA`) และ 1 กรณี self-bias (J4: รากคือ 2 mA และ 8 mA; 8 mA ให้ `VGS = −8 V < VP` จึงปฏิเสธ; 2 mA ให้ `VGS = −2 V` จึงใช้ได้; `VDS = 15 − 2×3 = 9 V ≥ 2 V`) รวมคำเตือน J5 และการจัดการ error J6

- [ ] **ขั้นตอนที่ 4: ตรวจด้วยชุดทดสอบเต็มอีกครั้ง**

รัน: `python -m unittest discover -s tests -v`
คาดหวัง: การทดสอบ 11 รายการ PASS ทั้งหมด จากนั้น `git status --short` ควรแสดงเฉพาะ `docs/ideas.md` และ `docs/validation.md` ที่ยังไม่ได้ track

- [ ] **ขั้นตอนที่ 5: Commit**

```bash
git add docs/ideas.md docs/validation.md
git commit -m "docs(jfet): add brainstorm record and verification evidence"
```

---

## บันทึกภายหลังการดำเนินงาน (แปลและปรับปรุงเป็นภาษาไทย)

- แก้ปัญหาจุดปลายของกราฟที่เกิดจาก floating point (`--vp -1.89` เคย error) และเพิ่มการปฏิเสธค่า `nan/inf` พร้อมการทดสอบถดถอยใน `tests/test_regressions.py`
- รวม history กับ `Initial commit` ของ GitHub แทนการ force push และคง README ฉบับสมบูรณ์ของโปรเจกต์
- แปลเอกสารทั้งหมดเป็นภาษาตามที่ผู้ใช้ต้องการ
