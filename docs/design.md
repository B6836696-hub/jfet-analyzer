# JFET Analyzer — Software Design (Lab 05)

> Design reviewed and approved by me — 2026-12-15.
> Reason: the worksheet already fixes the physics model, the equations, the unit
> convention and the validation cases, so the remaining decisions (CLI + matplotlib,
> mA/kΩ/V units, bisection on VGS) are small and directly testable. Keeping the
> transfer model and the self-bias solver in separate modules lets each part be run
> and checked independently before it is combined.

## 1. Intent and why

A second-year electrical-engineering student needs a small, auditable Python tool
that answers two questions for a single N-channel JFET:

1. What is the DC transfer characteristic `ID` vs `VGS` under the Shockley model?
2. Where is the DC self-bias operating point Q, and is the model actually valid there?

The tool is for learning and verification, not for device characterisation. Its value
is that every number can be reproduced by hand from the equations in the worksheet.

## 2. Goals / non-goals / anti-goals

**Goals**
- Compute Shockley transfer current only inside `VP ≤ VGS ≤ 0`, with `VP < 0`.
- Treat `VGS ≤ VP` as cutoff (~0 A) and reject `VGS > 0` as out of scope.
- Solve self-bias for the single physical root in `VP ≤ VGS ≤ 0`.
- Check the saturation condition `VDS ≥ VGS − VP` and emit a Warning when it fails.
- Show units on every input and output; produce a labelled transfer plot.
- Provide ≥4 manual verification cases with Expected / Observed / PASS–FAIL.

**Non-goals**: AC/small-signal analysis, MOSFETs, SPICE/ngspice, Flask/web UI,
Playwright, unit-test frameworks beyond Python's stdlib `unittest`, pandas/SciPy.

**Anti-goals** (would make this a failure even if it runs): reporting the second,
non-physical quadratic root as the Q-point; multiplying mA by Ω without conversion;
presenting a result as valid when `VDS < VGS − VP`.

## 3. Constraints (verbatim from the worksheet)

- `ID = IDSS (1 − VGS / VP)^2`, valid for `VP ≤ VGS ≤ 0`.
- `VP = VGS(off) < 0` for an N-channel JFET.
- `VGS ≤ VP` → cutoff (current ≈ 0); `VGS > 0` → outside Lab 5 scope, no quadratic.
- Self-bias: `VG ≈ 0`, `VS = ID·RS`, `VGS = −ID·RS`,
  `VD = VDD − ID·RD`, `VDS = VDD − ID(RD + RS)`.
- Saturation model condition: `VDS ≥ VGS − VP`; otherwise show Warning, not success.
- Units: choose **mA, kΩ, V** consistently (mA × kΩ = V). Never mix unit systems.
- One JFET type, DC transfer + DC self-bias only; CLI / notebook / simple plot.
- One student = one new project = one new GitHub repository (not the old BJT repo).

## 4. Approaches considered

| Approach | Trade-off | Decision |
|---|---|---|
| CLI (argparse) + matplotlib script | No dependencies beyond matplotlib; fully reproducible from a command line; easy to paste commands into Moodle | **Chosen** |
| Jupyter notebook | Nice inline plot, but adds a runtime and makes reproducible CLI evidence harder | Rejected |
| Analytical quadratic root + manual filter | Fast, but the two roots are easy to misselect and the failure mode is silent | Rejected |
| Bisection on `VGS ∈ [VP, 0]` | Unique root (the function is monotonic there), so the physical root is selected by construction; a handful of lines with stdlib only | **Chosen** |

## 5. Chosen design (my calls)

**Unit convention:** all currents in mA, all resistances in kΩ, all voltages in V.
Therefore `VGS = −ID·RS` is valid without extra conversion.

**Module boundaries:**
- `src/jfet_model.py` — `transfer_current(idss_ma, vp_v, vgs_v)` and
  `transfer_curve(idss_ma, vp_v, n_points=41)`. Owns physics validation and cutoff.
- `src/self_bias.py` — `solve_self_bias(vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v)`.
  Owns bisection, Q-point, region check and warning text.
- `src/cli.py` — argparse entry points `transfer` and `self-bias`; owns printing
  and optional plot generation. No physics here.
- `tests/` — stdlib `unittest` cases pinning the equations and failure modes.

**Data flow:** `User Inputs → Validate → {Transfer Model | Self-Bias Solver} →
Result (table + plot) + Status/Warning → Student Verify (validation.md)`.

**Interfaces:**
- `transfer_current(...) -> float` (mA). Raises `ValueError` for `VP >= 0`,
  `IDSS <= 0`, or `VGS > 0`; returns `0.0` for `VGS <= VP`.
- `transfer_curve(...) -> list[tuple[float, float]]` of `(VGS_V, ID_mA)`, endpoints included.
- `solve_self_bias(...) -> dict` with keys
  `vgsq_v, idq_ma, vdsq_v, vdsat_v, status, message`.

## 6. What is left to the builder

Nothing at the design level. Implementation details (exact bisection tolerance,
number of curve samples, CLI flag names) are in the plan and are my calls.
