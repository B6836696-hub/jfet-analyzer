"""FET DC bias and Q-point physics engine for Lab 06.

Unit convention: currents in mA, resistances in kOhm, voltages in V,
e-MOSFET K in mA/V^2. Therefore mA * kOhm = V with no conversion.

This module is the single source of truth for both the unittest suite and
the Web API. All 9 worksheet cases EE01-EE09 share one solver.
"""

import math

INPUT_LABELS = {
    "VDD": ("VDD", "V"),
    "VGG": ("VG (Gate Bias)", "V"),
    "VG": ("VG (Gate Bias)", "V"),
    "RD": ("RD", "kΩ"),
    "RS": ("RS", "kΩ"),
    "RG": ("RG", "kΩ"),
    "R1": ("R1", "kΩ"),
    "R2": ("R2", "kΩ"),
    "IDSS": ("IDSS", "mA"),
    "VP": ("VP = VGS(off)", "V"),
    "VT": ("VT (Threshold)", "V"),
    "K": ("K", "mA/V²"),
}

CASE_SPECS = {
    "EE01": {
        "device": "JFET", "bias": "Fixed Bias",
        "params": {"VDD": 15.0, "RD": 2.0, "RS": 0.0, "IDSS": 8.0, "VP": -4.0, "VG": -1.0},
        "equation": "ID = IDSS(1 − VGS/VP)² ; VGS = VG (Source grounded)",
    },
    "EE02": {
        "device": "JFET", "bias": "Self-Bias",
        "params": {"VDD": 15.0, "RD": 2.0, "RS": 1.0, "IDSS": 8.0, "VP": -4.0},
        "equation": "ID = IDSS(1 − VGS/VP)² ; VGS = −ID·RS",
    },
    "EE03": {
        "device": "JFET", "bias": "Voltage-Divider Bias",
        "params": {"VDD": 15.0, "RD": 1.0, "RS": 1.0, "IDSS": 8.0, "VP": -4.0, "R1": 400.0, "R2": 100.0},
        "equation": "VG = VDD·R2/(R1+R2) ; VGS = VG − ID·RS ; Shockley",
    },
    "EE04": {
        "device": "d-MOSFET", "bias": "Fixed Bias",
        "params": {"VDD": 15.0, "RD": 0.5, "RS": 0.0, "IDSS": 8.0, "VP": -4.0, "VG": 1.0},
        "equation": "ID = IDSS(1 − VGS/VP)² ; VGS = VG (d-MOSFET อนุญาต VGS > 0)",
    },
    "EE05": {
        "device": "d-MOSFET", "bias": "Self-Bias",
        "params": {"VDD": 15.0, "RD": 0.5, "RS": 0.2, "IDSS": 8.0, "VP": -4.0},
        "equation": "ID = IDSS(1 − VGS/VP)² ; VGS = −ID·RS",
    },
    "EE06": {
        "device": "d-MOSFET", "bias": "Voltage-Divider Bias",
        "params": {"VDD": 15.0, "RD": 0.5, "RS": 0.2, "IDSS": 8.0, "VP": -4.0, "R1": 400.0, "R2": 100.0},
        "equation": "VG = VDD·R2/(R1+R2) ; VGS = VG − ID·RS ; Shockley",
    },
    "EE07": {
        "device": "e-MOSFET", "bias": "Fixed Bias",
        "params": {"VDD": 15.0, "RD": 2.0, "RS": 0.0, "VT": 2.0, "K": 1.0, "VG": 4.0},
        "equation": "ID = K(VGS − VT)² ; VGS = VG (Source grounded)",
    },
    "EE08": {
        "device": "e-MOSFET", "bias": "Voltage-Divider Bias",
        "params": {"VDD": 15.0, "RD": 2.0, "RS": 0.5, "VT": 2.0, "K": 0.5, "R1": 200.0, "R2": 100.0},
        "equation": "VG = VDD·R2/(R1+R2) ; VGS = VG − ID·RS ; ID = K(VGS − VT)²",
    },
    "EE09": {
        "device": "e-MOSFET", "bias": "Drain Feedback Bias",
        "params": {"VDD": 12.0, "RD": 2.0, "RS": 0.0, "VT": 2.0, "K": 1.0, "RG": 100.0},
        "equation": "ID = K(VGS − VT)² ; VGS ≈ VD = VDD − ID·RD (IG ≈ 0)",
    },
}

BISES = 200
TOL = 1e-9


def _is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _json_safe_inputs(params: dict) -> dict:
    """Replace non-finite values so the API response is always strict JSON."""
    return {k: (v if _is_number(v) else str(v)) for k, v in params.items()}


def _empty_result(case_id: str, spec: dict, params: dict, status: str, message: str) -> dict:
    return {
        "case": case_id,
        "device": spec["device"],
        "bias": spec["bias"],
        "inputs": _json_safe_inputs(params),
        "idq_ma": None,
        "vgsq_v": None,
        "vdsq_v": None,
        "vg_v": None,
        "vs_v": None,
        "vd_v": None,
        "vdsat_v": None,
        "status": status,
        "message": message,
        "equation": spec["equation"],
        "transfer_points": [],
        "bias_points": [],
        "load_line": None,
        "q_transfer": None,
        "q_load": None,
    }


def _device_id(device: str, vgs: float, p: dict) -> float:
    """Drain current from the device transfer equation (mA)."""
    if device in ("JFET", "d-MOSFET"):
        if device == "JFET" and vgs > TOL:
            raise ValueError("JFET VGS > 0 อยู่นอกข้อจำกัดของแบบจำลอง (Gate ต้องไม่ forward bias)")
        if vgs <= p["VP"]:
            return 0.0
        return p["IDSS"] * (1.0 - vgs / p["VP"]) ** 2
    if vgs <= p["VT"]:
        return 0.0
    return p["K"] * (vgs - p["VT"]) ** 2


def _gate_voltage(bias: str, p: dict) -> float:
    if bias == "Fixed Bias":
        return p["VG"]
    if bias == "Self-Bias":
        return 0.0
    if bias == "Voltage-Divider Bias":
        return p["VDD"] * p["R2"] / (p["R1"] + p["R2"])
    if bias == "Drain Feedback Bias":
        return p["VDD"]  # upper bound at ID = 0; actual VG = VD at Q
    raise ValueError("Unknown bias: %s" % bias)


def _bias_id(bias: str, vgs: float, p: dict, vg: float) -> float:
    """Drain current implied by the circuit bias relation at a given VGS."""
    if bias == "Fixed Bias":
        return (vg - vgs) / p["RS"] if p["RS"] > 0 else float("inf")
    if bias == "Self-Bias":
        return -vgs / p["RS"]
    if bias == "Voltage-Divider Bias":
        return (vg - vgs) / p["RS"] if p["RS"] > 0 else float("inf")
    if bias == "Drain Feedback Bias":
        return (p["VDD"] - vgs) / p["RD"]
    raise ValueError("Unknown bias: %s" % bias)


def _validate(spec: dict, params: dict) -> str | None:
    """Return an error message if any input is invalid, else None."""
    required = set(spec["params"])
    if set(params) != required:
        return "พารามิเตอร์ไม่ตรงกับวงจร: ต้องมี %s" % ", ".join(sorted(required))
    for key, value in params.items():
        if not _is_number(value):
            return "%s ต้องเป็นตัวเลขที่เป็นจำนวนจำกัด" % key
    if params["VDD"] <= 0:
        return "VDD ต้องมากกว่า 0 V"
    if params["RD"] < 0 or params["RS"] < 0 or params["RD"] + params["RS"] <= 0:
        return "RD/RS ต้องไม่ติดลบ และ RD + RS ต้องมากกว่า 0 kΩ เพื่อให้มี Drain Load Line"
    device = spec["device"]
    if device in ("JFET", "d-MOSFET"):
        if params["IDSS"] <= 0 or params["VP"] >= 0:
            return "IDSS ต้องมากกว่า 0 mA และ VP = VGS(off) ต้องน้อยกว่า 0 V"
    else:
        if params["VT"] <= 0 or params["K"] <= 0:
            return "VT ต้องมากกว่า 0 V และ K ต้องมากกว่า 0 mA/V²"
    bias = spec["bias"]
    if bias in ("Voltage-Divider Bias",) and (params["R1"] <= 0 or params["R2"] <= 0):
        return "R1 และ R2 ต้องมากกว่า 0 kΩ"
    if bias == "Drain Feedback Bias" and params["RD"] <= 0:
        return "Feedback Bias ต้องการ RD > 0 kΩ"
    if bias == "Self-Bias" and params["RS"] <= 0:
        return "Self-Bias ต้องการ RS > 0 kΩ"
    return None


def _solve_q(spec: dict, p: dict) -> tuple[float, float, str, str]:
    """Return (vgsq, idq, status, note) for the physical operating point."""
    device, bias = spec["device"], spec["bias"]
    vg = _gate_voltage(bias, p)
    v_min = p["VP"] if device in ("JFET", "d-MOSFET") else p["VT"]

    if bias in ("Fixed Bias", "Voltage-Divider Bias") and p["RS"] == 0:
        vgsq = vg
        if device == "JFET" and vgsq > TOL:
            return vgsq, 0.0, "INVALID", "JFET ที่ VGS > 0 อยู่นอกข้อจำกัดของแบบจำลอง (Gate forward bias)"
        if vgsq <= v_min:
            return vgsq, 0.0, "CUTOFF", "VGS ≤ %s อุปกรณ์อยู่ในบริเวณ Cutoff" % ("VP" if device != "e-MOSFET" else "VT")
        return vgsq, _device_id(device, vgsq, p), "SOLVED", ""

    if bias == "Self-Bias":
        v_up = 0.0
    elif bias == "Drain Feedback Bias":
        v_up = p["VDD"]
    else:  # Fixed/Divider with RS > 0
        v_up = min(vg, 0.0) if device == "JFET" else vg
        # With JFET and VG > 0, check whether a root with VGS <= 0 exists.
        if device == "JFET" and vg > 0:
            if _device_id(device, 0.0, p) < _bias_id(bias, 0.0, p, vg):
                return 0.0, 0.0, "INVALID", "ไม่มี Physical Root ที่ VGS ≤ 0 สำหรับ JFET ด้วยค่า VG/RS นี้"

    if v_up <= v_min:
        limit = "VT" if device == "e-MOSFET" else "VP"
        note = ("VDD ≤ %s อุปกรณ์ไม่เปิดนำกระแส" % limit if bias == "Drain Feedback Bias"
                else "VG ≤ %s อุปกรณ์อยู่ในบริเวณ Cutoff" % limit)
        return v_up, 0.0, "CUTOFF", note

    def residual(vgs: float) -> float:
        return _device_id(device, vgs, p) - _bias_id(bias, vgs, p, vg)

    low, high = v_min, v_up
    for _ in range(BISES):
        mid = (low + high) / 2.0
        if residual(mid) > 0:
            high = mid
        else:
            low = mid
    vgsq = (low + high) / 2.0
    idq = _device_id(device, vgsq, p)
    return vgsq, idq, "SOLVED", ""


def _transfer_points(spec: dict, p: dict, vgsq: float | None) -> list[tuple[float, float]]:
    device = spec["device"]
    if device == "e-MOSFET":
        # Keep the plot near Q: the square law grows very fast for large VGS,
        # which would crush Q into the bottom of the graph.
        lo = p["VT"]
        hi = max(p["VT"] + 1.0, (vgsq or p["VT"]) + 1.0)
    elif device == "d-MOSFET":
        # Allow enhancement-mode VGS > 0 without truncating before Q.
        lo = p["VP"]
        hi = max(0.0, (vgsq or 0.0) + 0.5)
    else:
        lo, hi = p["VP"], 0.0
    n = 61
    step = (hi - lo) / (n - 1)
    pts = []
    for i in range(n):
        vgs = min(hi, lo + i * step)
        if device == "JFET":
            vgs = min(0.0, vgs)
        pts.append((round(vgs, 9), round(_device_id(device, vgs, p), 9)))
    return pts


def _bias_points(spec: dict, p: dict, vg: float, vgs_hi: float) -> list[tuple[float, float]]:
    bias = spec["bias"]
    v_min = p["VP"] if spec["device"] in ("JFET", "d-MOSFET") else p["VT"]
    lo = max(v_min - 0.2, -5.0) if spec["device"] != "e-MOSFET" else max(0.0, p["VT"] - 0.2)
    hi = max(vgs_hi, vg + 0.5)
    if bias in ("Fixed Bias", "Voltage-Divider Bias") and p["RS"] == 0:
        vg_safe = min(vg, 0.0) if spec["device"] == "JFET" else vg
        y = 0.0 if vg <= v_min else _device_id(spec["device"], vg_safe, p)
        return [(vg_safe, 0.0), (vg_safe, max(y, 1.0))]
    n = 61
    step = (hi - lo) / (n - 1)
    pts = []
    for i in range(n):
        vgs = min(hi, lo + i * step)
        try:
            val = _bias_id(bias, vgs, p, vg)
        except ValueError:
            continue
        if math.isfinite(val) and val >= -TOL and val <= p["VDD"] / max(p["RD"] + p["RS"], 1e-9) * 1.5:
            pts.append((round(vgs, 9), round(max(0.0, val), 9)))
    return pts


def solve_case(case_id: str, params: dict | None = None) -> dict:
    """Solve one of EE01-EE09 with optional parameter overrides.

    Returns a structured dict with Q-point, node voltages, operating status,
    equation and graph data. Invalid inputs return status='INVALID' rather
    than raising, so the Web UI can explain the problem to the learner.
    """
    spec = CASE_SPECS.get(case_id) if isinstance(case_id, str) else None
    if spec is None:
        return {
            "case": case_id, "device": None, "bias": None, "inputs": params or {},
            "idq_ma": None, "vgsq_v": None, "vdsq_v": None, "vg_v": None,
            "vs_v": None, "vd_v": None, "vdsat_v": None,
            "status": "INVALID", "message": "ไม่พบรหัสวงจรที่รองรับ (EE01–EE09)",
            "equation": "", "transfer_points": [], "bias_points": [],
            "load_line": None, "q_transfer": None, "q_load": None,
        }

    p = dict(spec["params"])
    if params:
        p.update(params)
    err = _validate(spec, p)
    if err:
        return _empty_result(case_id, spec, p, "INVALID", err)

    vgsq, idq, solve_status, note = _solve_q(spec, p)
    if solve_status == "INVALID":
        return _empty_result(case_id, spec, p, "INVALID", note)
    bias = spec["bias"]
    vg = p["VG"] if bias == "Fixed Bias" else (
        0.0 if bias == "Self-Bias" else
        (p["VDD"] * p["R2"] / (p["R1"] + p["R2"]) if bias == "Voltage-Divider Bias" else None)
    )
    vs = idq * p["RS"]
    vd = p["VDD"] - idq * p["RD"]
    if bias == "Drain Feedback Bias":
        vg = vd
    vds = vd - vs
    vdsat = vgsq - (p["VP"] if spec["device"] in ("JFET", "d-MOSFET") else p["VT"])
    vds_max = p["VDD"]
    id_max = p["VDD"] / (p["RD"] + p["RS"])

    if solve_status == "CUTOFF":
        status, message = "CUTOFF", note + " ; IDQ ≈ 0, VDSQ ≈ VDD"
    elif vds >= vdsat - TOL:
        status = "VALID"
        message = "แบบจำลองใช้ได้: อยู่ในบริเวณ Saturation (VDS ≥ %s)" % (
            "VGS − VP" if spec["device"] in ("JFET", "d-MOSFET") else "VGS − VT"
        )
    else:
        status = "WARNING"
        message = ("WARNING: VDS (%.3f V) < %s (%.3f V) → ไม่อยู่ในบริเวณ Saturation "
                   "แบบจำลอง DC นี้ไม่เพียงพอที่จะยืนยัน Q-point ที่ใช้งานได้" % (
                       vds, "VGS − VP" if spec["device"] in ("JFET", "d-MOSFET") else "VGS − VT", vdsat))

    tpts = _transfer_points(spec, p, vgsq if solve_status == "SOLVED" else None)
    bpts = _bias_points(spec, p, vg if vg is not None else p["VDD"], max(t[0] for t in tpts))
    return {
        "case": case_id,
        "device": spec["device"],
        "bias": spec["bias"],
        "inputs": _json_safe_inputs(p),
        "idq_ma": round(idq, 9),
        "vgsq_v": round(vgsq, 9),
        "vdsq_v": round(vds, 9),
        "vg_v": round(vg, 9),
        "vs_v": round(vs, 9),
        "vd_v": round(vd, 9),
        "vdsat_v": round(vdsat, 9),
        "status": status,
        "message": message,
        "equation": spec["equation"],
        "transfer_points": tpts,
        "bias_points": bpts,
        "load_line": {
            "vds_max": round(vds_max, 9),
            "id_max": round(id_max, 9),
            "points": [(0.0, round(id_max, 9)), (round(vds_max, 9), 0.0)],
        },
        "q_transfer": (round(vgsq, 9), round(idq, 9)),
        "q_load": (round(vds, 9), round(idq, 9)),
    }
