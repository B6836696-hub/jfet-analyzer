# docs/validation.md — Verification evidence (Lab 05)

All **Observed** values below were copied from real program runs on 2026-12-15,
not from the model's expected behaviour. Commands used:

```bash
python -m src.cli transfer --idss 8 --vp -4 --plot
python -m src.cli self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
python -m src.cli self-bias --vdd 6  --rd 2 --rs 1 --idss 8 --vp -4
python -c "from src.jfet_model import transfer_current as f; print(f(8,-4,0), f(8,-4,-4), f(8,-4,-5), f(8,-4,-2))"
python -m unittest discover -s tests -v
```

## Results (J1–J6)

| Case | Input / condition | Expected | Observed | PASS/FAIL |
|---|---|---|---|---|
| J1 | `IDSS=8 mA, VP=−4 V, VGS=0 V` | `ID = IDSS = 8 mA` | `8.0` | **PASS** |
| J2 | `IDSS=8 mA, VP=−4 V, VGS=−4 V` (cutoff) | `ID ≈ 0 mA` | `0.0` | **PASS** |
| J2b | same, `VGS=−5 V` (below VP) | `ID ≈ 0 mA`, no quadratic outside range | `0.0` | **PASS** |
| J3 | `IDSS=8 mA, VP=−4 V, VGS=−2 V` | `ID = 2 mA` | `2.0` | **PASS** |
| J4 | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=−4 V` | `IDQ=2 mA, VGSQ=−2 V, VDSQ=9 V`, `VGS=−ID·RS`, `VDS≥VGS−VP=2 V`, VALID | `IDQ=2.000 mA, VGSQ=−2.000 V, VDSQ=9.000 V, VGS−VP=2.000 V, Status: VALID` | **PASS** |
| J5 | same as J4 but `VDD=6 V` | same Q-point, but `VDS=0 V < 2 V` → Warning (not false success) | `IDQ=2.000 mA, VGSQ=−2.000 V, VDSQ=0.000 V, Status: WARNING` + `WARNING: VDS < VGS - VP; Shockley saturation model not applicable (device is not in pinch-off/saturation).` | **PASS** |
| J6a | `VGS=0.5 V > 0` | reject as out of scope | `ValueError: VGS > 0 is outside this lab's model scope (got 0.5 V)` | **PASS** |
| J6b | `VP=0 V` (N-channel must have `VP<0`) | reject | `ValueError: VP must be negative for an N-channel JFET (got 0 V)` | **PASS** |
| J6c | `IDSS=0 mA` | reject | `ValueError: IDSS must be positive (got 0 mA)` | **PASS** |
| J6d | non-finite input e.g. `--vdd nan` | reject, never print plausible `nan` results | `ValueError: VDD, RD, RS, IDSS and VP must be finite numbers` | **PASS** |

Automated suite: `python -m unittest discover -s tests -v` → **11 tests, OK**.

## Hand calculation — one Transfer case (J3)

With `IDSS = 8 mA`, `VP = −4 V`, `VGS = −2 V`:

```
1 − VGS/VP = 1 − (−2)/(−4) = 1 − 0.5 = 0.5
ID = 8 × (0.5)² = 8 × 0.25 = 2 mA
```

Program observed `2.0 mA` → matches.

## Hand calculation — one Self-Bias case (J4) and root selection

Self-bias: `VGS = −ID·RS = −ID` (RS = 1 kΩ, ID in mA). Substitute into Shockley:

```
ID = 8(1 − VGS/−4)² = 8(1 − ID/4)²
   = 8 − 4ID + 0.5ID²
0.5ID² − 5ID + 8 = 0  →  ID² − 10ID + 16 = 0
ID = (10 ± 6)/2  →  ID = 2 mA or ID = 8 mA
```

Selecting the **physical root**:
- `ID = 8 mA` → `VGS = −8 V`, which is `< VP (−4 V)` → outside `VP ≤ VGS ≤ 0`,
  so it is a cutoff-region algebraic root and must be rejected.
- `ID = 2 mA` → `VGS = −2 V`, inside `[−4, 0]` → **physical root**, accepted.

Then `VDS = VDD − ID(RD + RS) = 15 − 2×(2 + 1) = 9 V`.
Saturation check: `VGS − VP = −2 − (−4) = 2 V`; `9 V ≥ 2 V` → VALID. ✓

Program observed `IDQ=2.000 mA, VGSQ=−2.000 V, VDSQ=9.000 V, Status: VALID`
→ matches. The solver finds this root by bisection on `VGS ∈ [VP, 0]`, where
`g(VGS) = ID(VGS) + VGS/RS` is monotonic increasing, so the non-physical root at
`VGS = −8 V` is excluded by construction rather than by a post-hoc filter.

For J5 (`VDD = 6 V`): `VDS = 6 − 2×3 = 0 V < 2 V` → the JFET is not in
pinch-off/saturation, so the Shockley saturation model does not apply. The tool
reports **WARNING** instead of presenting the numbers as a valid Q-point. ✓

## Notes

- Units: mA × kΩ = V. No SI/mixed-unit multiplication was used.
- Plot evidence: `outputs/transfer_curve.png` has labelled axes rendered as
  `V_GS (V)` and `I_D (mA)` (subscripted via matplotlib mathtext), grid, and is
  generated from the printed 41-point table (−4.0 → 0.0 V).
- No AI-drawn picture was substituted for computed results; every observed value
  above came from the program run commands listed at the top.
