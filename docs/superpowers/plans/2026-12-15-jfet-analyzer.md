# JFET Analyzer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a reproducible Python CLI that computes an N-channel JFET Shockley transfer curve and DC self-bias Q-point with explicit units, physical-root selection and a saturation-model warning.

**Architecture:** Three small modules — a pure transfer model, a self-bias solver using bisection on `VGS ∈ [VP, 0]`, and a thin argparse CLI that prints tables and optionally writes a matplotlib plot. Physics validation lives in the model/solver; the CLI only formats. Tests use stdlib `unittest` so no extra dependency is introduced.

**Tech Stack:** Python 3.12, stdlib (`argparse`, `unittest`, `math`), matplotlib 3.11 (plot only).

**Spec:** `docs/design.md` (this plan implements it). Worksheet constraints copied below.

## Global Constraints

- `ID = IDSS (1 − VGS/VP)^2`, valid only for `VP ≤ VGS ≤ 0`; `VP < 0` for N-channel.
- `VGS ≤ VP` → cutoff, current ≈ 0; `VGS > 0` → reject as out of scope.
- `VGS = −ID·RS`; `VDS = VDD − ID(RD + RS)`; saturation check `VDS ≥ VGS − VP`.
- Units: **mA currents, kΩ resistances, V voltages** throughout. `mA × kΩ = V`.
- Bisection on **VGS**, not ID, so the unique monotonic root in `[VP, 0]` is selected.
- Never present a `VDS < VGS − VP` result as a valid Q-point; show Warning.
- One new repo `jfet-analyzer`; do not reuse the old BJT repository.
- No web framework, ngspice, pandas, SciPy or third-party test framework.

## Review Focus

These inputs/conditions are not all obvious from the happy path; each has a test in the owning task:

1. `VGS = 0` must give `ID = IDSS` (J1) — test in Task 1.
2. `VGS = VP` / `VGS < VP` must give ~0 without applying the quadratic outside range (J2) — Task 1.
3. `VGS > 0` and `VP >= 0` must raise `ValueError`, not return a number (J6) — Task 1.
4. `VGS = −2 V, IDSS = 8 mA, VP = −4 V` must give `ID = 2 mA` (J3) — Task 1.
5. Self-bias must pick `ID = 2 mA / VGS = −2 V`, **not** the other quadratic root `ID = 8 mA / VGS = −8 V` (J4) — Task 2.
6. `VDD = 6 V` (vs 15 V) must keep the same Q-point but emit a saturation Warning (J5) — Task 2.
7. `RS = 0` or `VDD <= 0` must be rejected — Task 2.
8. CLI must show units and a Warning line, and the generated plot must have labelled axes — Task 3.

---

### Task 1: Transfer model

**Files:**
- Create: `src/jfet_model.py`
- Test: `tests/test_jfet_model.py`

**Interfaces:**
- Consumes: nothing (leaf module).
- Produces: `transfer_current(idss_ma: float, vp_v: float, vgs_v: float) -> float`;
  `transfer_curve(idss_ma: float, vp_v: float, n_points: int = 41) -> list[tuple[float, float]]`.

- [ ] **Step 1: Write the failing tests**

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

- [ ] **Step 2: Run tests; confirm they fail on the missing import**

Run: `python -m unittest discover -s tests -p "test_jfet_model.py" -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'src'`.

- [ ] **Step 3: Implement `src/jfet_model.py`**

Validate `VP < 0`, `IDSS > 0`; reject `VGS > 0` with `ValueError`; return `0.0`
for `VGS <= VP`; otherwise compute `IDSS * (1 - VGS/VP)**2`. `transfer_curve`
uses a linear loop from `VP` to `0` with `n_points` samples and returns
`[(vgs, transfer_current(...)) for ...]`. Add `src/__init__.py` (empty).

- [ ] **Step 4: Run tests; confirm all pass**

Run: `python -m unittest discover -s tests -p "test_jfet_model.py" -v`
Expected: 7 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/__init__.py src/jfet_model.py tests/test_jfet_model.py
git commit -m "feat(jfet): add Shockley transfer model and curve"
```

---

### Task 2: Self-bias solver

**Files:**
- Create: `src/self_bias.py`
- Test: `tests/test_self_bias.py`

**Interfaces:**
- Consumes: `transfer_current` from `src/jfet_model.py`.
- Produces: `solve_self_bias(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v) -> dict` with
  `vgsq_v, idq_ma, vdsq_v, vdsat_v, status, message`.

- [ ] **Step 1: Write the failing tests**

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

- [ ] **Step 2: Run tests; confirm they fail on the missing import**

Run: `python -m unittest discover -s tests -p "test_self_bias.py" -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'src.self_bias'`.

- [ ] **Step 3: Implement `src/self_bias.py`**

Reject `VDD <= 0`, `RS <= 0`, `RD < 0`, and delegate device validation via
`transfer_current(idss, vp, 0.0)`. Define
`g(vgs) = transfer_current(idss, vp, vgs) + vgs/rs` on `[vp, 0]`; it is monotonic
increasing there, so a 200-step bisection converges to the unique physical root.
Then `idq = -vgsq/rs`, `vds = vdd - idq*(rd+rs)`, `vdsat = vgsq - vp`.
Status `VALID` with message `Q-point is in saturation (VDS >= VGS - VP).`
when `vds >= vdsat`, else `WARNING` with
`WARNING: VDS < VGS - VP; Shockley saturation model not applicable.`

- [ ] **Step 4: Run tests; confirm all pass**

Run: `python -m unittest discover -s tests -v`
Expected: 11 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add src/self_bias.py tests/test_self_bias.py
git commit -m "feat(jfet): add self-bias Q-point solver with region check"
```

---

### Task 3: CLI, plot and project docs

**Files:**
- Create: `src/cli.py`, `README.md`, `outputs/.gitkeep`
- Modify: `docs/design.md` (verify it already contains the approval line — no change needed)
- Test: manual commands in Step 4

**Interfaces:**
- Consumes: both modules above.
- Produces: `python -m src.cli transfer --idss 8 --vp -4 [--plot]` and
  `python -m src.cli self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4`.

- [ ] **Step 1: Implement `src/cli.py`**

Use `argparse` with subcommands `transfer` and `self-bias`. `transfer` prints a
two-column table `VGS (V) | ID (mA)` for `transfer_curve(...)` and, with `--plot`,
writes `outputs/transfer_curve.png`: x-axis `VGS (V)`, y-axis `ID (mA)`, title
`N-channel JFET Transfer Characteristic (IDSS=..., VP=... V)`, grid and markers.
`self-bias` prints VDD/RD/RS/IDSS/VP inputs with units, then IDQ, VGSQ, VDSQ,
VGS−VP and the status message. Catch `ValueError` and print `Error: ...` with a
non-zero exit code instead of a traceback for bad input.

- [ ] **Step 2: Run the transfer command and inspect output**

Run: `python -m src.cli transfer --idss 8 --vp -4 --plot`
Expected: a 41-row table from −4.0 V to 0.0 V; first row ID 0.000 mA, last row
8.000 mA; file `outputs/transfer_curve.png` exists with labelled axes.

- [ ] **Step 3: Run the self-bias commands**

Run: `python -m src.cli self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4`
Expected: IDQ 2.000 mA, VGSQ −2.000 V, VDSQ 9.000 V, VGS−VP 2.000 V, status VALID.
Run: `python -m src.cli self-bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4`
Expected: same IDQ/VGSQ, VDSQ 0.000 V, status WARNING.

- [ ] **Step 4: Write `README.md`**

Include: purpose, unit convention, dependency check/install command, both run
commands with the exact test values above, an example output block, file map,
and a note that this is an idealised DC teaching model.

- [ ] **Step 5: Commit**

```bash
git add src/cli.py README.md outputs/.gitkeep outputs/transfer_curve.png
git commit -m "feat(jfet): add CLI, transfer plot and README"
```

---

### Task 4: Brainstorm record and validation evidence

**Files:**
- Create: `docs/ideas.md`, `docs/validation.md`

**Interfaces:**
- Consumes: real output of Task 3 commands (never invented values).
- Produces: the two required lab documents.

- [ ] **Step 1: Write `docs/ideas.md`**

Two sections: `Before AI` (user, problem, ≥5 lines of inputs/outputs/engineering
cautions, problem statement, minimum features, out-of-scope, rationale) and
`AI Review` (≥2 review points with accept/reject reasoning). Keep it believable as
a student's own pre-AI brainstorm.

- [ ] **Step 2: Capture real program output for J1–J6**

Run `python -m src.cli self-bias ...` for J4/J5 and a short inline Python one-liner
for J1/J2/J3/J6. Copy the observed values verbatim.

- [ ] **Step 3: Write `docs/validation.md`**

Table with ≥4 rows (use J1–J6) columns `Case | Input | Expected | Observed | PASS/FAIL`.
Add hand calculations for one Transfer case (J3: `(1−(−2/−4))² = 0.25 → 8×0.25 = 2 mA`)
and one Self-Bias case (J4: roots 2 mA and 8 mA; 8 mA gives VGS = −8 V < VP → reject;
2 mA gives VGS = −2 V → valid; VDS = 15 − 2×3 = 9 V ≥ 2 V). Include the J5 warning
and the J6 error handling.

- [ ] **Step 4: Verify with a fresh full-suite run**

Run: `python -m unittest discover -s tests -v`
Expected: 11 tests PASS. Then `git status --short` should show only `docs/ideas.md`
and `docs/validation.md` untracked.

- [ ] **Step 5: Commit**

```bash
git add docs/ideas.md docs/validation.md
git commit -m "docs(jfet): add brainstorm record and verification evidence"
```
