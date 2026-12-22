# การออกแบบ Lab 06 — FET Bias & Q-Point Analyzer (Web UI)

> **Design reviewed and approved by me** — 2026-12-22
> (ทบทวนและอนุมัติแบบโดยผู้เรียน หลัง summarize แนวทางจากใบงาน Lab 06)
> เหตุผล: ใบงาน Lab 06 กำหนดเฉพาะความต้องการเชิงวิศวกรรม ไม่บังคับ Framework หรือหน้าจอ จึงเลือกต่อยอด repository `jfet-analyzer` จาก Lab 5 โดยแยก **engine ฟิสิกส์ใน Python** ออกจาก **Web UI** เพื่อให้สมการชุดเดียวถูกทดสอบได้และหน้าเว็บไม่ต้อง duplicate สมการ

## 1. เจตนา

ต่อยอดเครื่องมือ JFET จาก Lab 5 ให้เป็นระบบ Web ที่ใช้ศึกษา DC Q-point ของ FET ทั้ง 3 ตระกูล (JFET, d-MOSFET, e-MOSFET) ผ่าน 9 การประยุกต์ EE01–EE09 และ 4 วิธีไบอัส (Fixed, Self, Voltage-Divider, Drain-to-Gate Feedback) โดยผู้ใช้ปรับพารามิเตอร์ปัจจุบันแล้วเห็น จุด Q, สถานะของแบบจำลอง และกราฟอัปเดตตามสมการจริง

## 2. เป้าหมาย / สิ่งที่ไม่ทำ

**เป้าหมาย:** ตาม ER-01…ER-06 ของใบงาน — ค่าอ้างอิง input ปัจจุบัน, ตรวจ Operating Region และ physical root, แสดง `IDQ, VGSQ, VDSQ, VG, VS, VD` พร้อมหน่วย, กราฟ Transfer×Bias Line และ Drain Load Line พร้อม Q, Schematic ที่ถูกต้อง, และหลักฐาน Coverage ครบ EE01–EE09

**ไม่ทำ:** AC/small-signal, SPICE/ngspice, p-MOSFET, MOSFET โหมดอื่นนอกเหนือจากแบบจำลองในใบงาน, Flask/Django/npm (ใช้ stdlib ล้วน)

**สิ่งที่ต้องหลีกเลี่ยง:** แสดง `MODEL_VALID` โดยไม่ตรวจ `VDS ≥ VGS−VP` หรือ `VDS ≥ VGS−VT`; ใช้ Shockley กับ e-MOSFET; เลือกรากที่ `VGS` อยู่นอกช่วงฟิสิกส์; วาด Shockley ตัดกับ Drain Load Line บนแกนคนละชุด

## 3. ข้อกำหนดทางอิเล็กทรอนิกส์ (คัดจากใบงาน)

- หน่วย: **V, kΩ, mA**, e-MOSFET ใช้ **K ใน mA/V²** → `mA × kΩ = V`
- JFET / d-MOSFET: `ID = IDSS(1 − VGS/VP)²`, `IDSS > 0`, `VP < 0`
  - JFET ใช้ได้เฉพาะ `VP ≤ VGS ≤ 0`; `VGS > 0` → INVALID; `VGS ≤ VP` → cutoff
  - d-MOSFET อนุญาต `VGS > 0` (โหมด enhancement) และ `VGS ≤ VP` → cutoff
  - Saturation: `VDS ≥ VGS − VP`
- e-MOSFET: `ID = K(VGS − VT)²`, `VT > 0`, `K > 0`; `VGS ≤ VT` → cutoff; Saturation: `VDS ≥ VGS − VT`
- Bias relations:
  - Fixed: `VGS = VG − ID·RS` (Source Grounded → `VGS = VG`)
  - Self: `VG ≈ 0`, `VGS = −ID·RS`
  - Divider: `VG = VDD·R2/(R1+R2)`, `VGS = VG − ID·RS`
  - Drain-to-Gate Feedback: `VG ≈ VD = VDD − ID·RD`; Source Grounded → `VGS ≈ VD`
- Node voltages: `VS = ID·RS`, `VD = VDD − ID·RD`, `VDS = VDD − ID(RD + RS)`
- ครบ 9 กรณี EE01–EE09 และสาธิตอย่างน้อย 1 กรณีต่อชนิด FET

## 4. แนวทางที่พิจารณา

| แนวทาง | ข้อ traded-off | ตัดสินใจ |
|---|---|---|
| Python stdlib HTTP server + HTML/JS + SVG | สมการอยู่ใน Python ชุดเดียวกับ Lab 5 ทดสอบด้วย `unittest` ได้; ไม่ติด Flask/npm; เปิดด้วยคำสั่งเดียว | **เลือก** |
| Flask + matplotlib | เพิ่ม dependency โดยไม่จำเป็นต่อข้อกำหนด | ไม่เลือก |
| HTML ไฟล์เดียวที่มี JS คำนวณเอง | เสี่ยงสมการซ้ำสองภาษาแล้วคลาดเคลื่อนกัน | ไม่เลือก |

## 5. โครงสร้างและสัญญาข้อมูล

```text
jfet-analyzer/
├── src/
│   ├── fet_core.py      # engine: CASE_SPECS, solve_case(), transfer/bias/load-line data
│   └── web_app.py       # stdlib HTTP server: / , /web/* , /api/cases , /api/analyze
├── web/
│   ├── index.html       # หน้าหลัก Web UI
│   ├── style.css        # styling ภาษาไทย
│   └── app.js           # UI + schematic SVG + กราฟ SVG + เรียก /api/analyze
├── docs/
│   ├── lab06_design.md  # เอกสารนี้
│   └── lab06_validation.md  # หลักฐาน EE01–EE09 + สมการ 3 ตระกูล + sensitivity + model limits
└── tests/
    ├── test_fet_core.py # 9 กรณี + cutoff/warning/invalid/root/sensitivity
    └── test_web_app.py  # HTTP smoke test ด้วย urllib
```

**สัญญา `solve_case(case_id: str, params: dict) -> dict`** (params เป็น dict ของตัวเลขที่override ค่าตั้งต้นของ case):
คืน dict มี `case, device, bias, inputs, idq_ma, vgsq_v, vdsq_v, vg_v, vs_v, vd_v, vdsat_v, status, message, equation, transfer_points, bias_points, load_line, q_transfer, q_load`
โดย `status ∈ {"VALID", "CUTOFF", "WARNING", "INVALID"}`; ถ้า `INVALID` ให้คืน `status` พร้อม `message` อธิบายแทนการยก exception (เพื่อให้ Web UI แสดงได้)

**วิธีหา root:** bisection บน `VGS` ในช่วงที่ฟังก์ชัน `ID_device(VGS) − ID_bias(VGS)` มีทิศทางเดียว → ได้ physical root เดียวโดยสร้างขึ้นมา ไม่เลือกจากรากกำลังสองภายหลัง

**ค่าอ้างอิง EE01–EE09 (V, kΩ, mA, mA/V²):**
| Case | ค่า |
|---|---|
| EE01 JFET Fixed | VDD=15, RD=2, RS=0, IDSS=8, VP=−4, VG=−1 |
| EE02 JFET Self | VDD=15, RD=2, RS=1, IDSS=8, VP=−4 |
| EE03 JFET Divider | VDD=15, RD=1, RS=1, IDSS=8, VP=−4, R1=400, R2=100 |
| EE04 d-MOSFET Fixed | VDD=15, RD=0.5, RS=0, IDSS=8, VP=−4, VG=+1 |
| EE05 d-MOSFET Self | VDD=15, RD=0.5, RS=0.2, IDSS=8, VP=−4 |
| EE06 d-MOSFET Divider | VDD=15, RD=0.5, RS=0.2, IDSS=8, VP=−4, R1=400, R2=100 |
| EE07 e-MOSFET Fixed | VDD=15, RD=2, RS=0, VT=2, K=1, VG=+4 |
| EE08 e-MOSFET Divider | VDD=15, RD=2, RS=0.5, VT=2, K=0.5, R1=200, R2=100 |
| EE09 e-MOSFET Feedback | VDD=12, RD=2, RS=0, VT=2, K=1, RG=100 |

## 6. การรัน

```bash
python -m src.web_app --port 8000
# เปิด http://127.0.0.1:8000
```
