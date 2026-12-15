# JFET Analyzer — Lab 05 (ENG29 2121)

A small, auditable Python tool for the **DC transfer characteristic** and
**DC self-bias operating point** of one N-channel JFET, using the idealised
Shockley model from the lab worksheet.

## Unit convention (important)

All currents are in **mA**, all resistances in **kΩ**, all voltages in **V**.
With this convention `mA × kΩ = V`, so `VGS = −ID·RS` needs no conversion.
Never mix this with SI (A, Ω) without converting.

## Model and limits

- `ID = IDSS (1 − VGS/VP)²` for `VP ≤ VGS ≤ 0`, with `VP < 0` (N-channel).
- `VGS ≤ VP` → cutoff (`ID ≈ 0`); `VGS > 0` → rejected (out of Lab 5 scope).
- Self-bias: `VGS = −ID·RS`, `VDS = VDD − ID(RD + RS)`.
- The Q-point is the **physical root** in `VP ≤ VGS ≤ 0`, found by bisection on
  `VGS` (monotonic on that interval, so the non-physical quadratic root is
  excluded by construction).
- Saturation check: `VDS ≥ VGS − VP`. If it fails the tool reports **WARNING**,
  not a "valid Q-point".

## Setup

```bash
python --version          # 3.12 used here
git --version
python -c "import matplotlib"   # needed only for --plot
python -m pip install matplotlib  # if the check above fails
```

## Run

Transfer curve (prints a table from VP to 0 V, and writes the plot):

```bash
python -m src.cli transfer --idss 8 --vp -4 --plot
```

Self-bias Q-point — normal case:

```bash
python -m src.cli self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
```

Expected output:

```text
IDQ   = 2.000 mA
VGSQ  = -2.000 V
VDSQ  = 9.000 V
VGS-VP= 2.000 V
Status: VALID
```

Self-bias — low VDD (model warning):

```bash
python -m src.cli self-bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

Expected output: `VDSQ = 0.000 V`, `Status: WARNING`, with the message
`WARNING: VDS < VGS - VP; Shockley saturation model not applicable (device is not in pinch-off/saturation).`

Run the automated checks:

```bash
python -m unittest discover -s tests -v
```

## Files

```text
jfet-analyzer/
├── README.md
├── src/
│   ├── __init__.py
│   ├── jfet_model.py    # transfer current + curve samples + validation
│   ├── self_bias.py     # bisection Q-point + saturation check
│   └── cli.py           # argparse commands and output formatting
├── tests/
│   ├── test_jfet_model.py
│   └── test_self_bias.py
├── docs/
│   ├── ideas.md         # own brainstorm + AI review
│   ├── design.md        # requirements, acceptance criteria, data flow
│   ├── validation.md    # manual reference comparison (J1–J6)
│   └── superpowers/
│       └── plans/       # implementation plan
└── outputs/
    └── transfer_curve.png
```

## Note

This is an idealised **DC teaching model**, not a device characterisation or a
guarantee of real-device performance in every operating region.
