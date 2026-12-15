"""DC self-bias Q-point solver for an N-channel JFET.

Unit convention: currents in mA, resistances in kOhm, voltages in V.
Because mA x kOhm = V, ``VGS = -ID * RS`` needs no unit conversion.
"""

import math

from src.jfet_model import transfer_current

BISECTION_STEPS = 200


def solve_self_bias(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> dict:
    """Solve for the physical self-bias operating point.

    The intersection of the Shockley transfer curve and ``VGS = -ID*RS`` is
    found by bisection on ``VGS`` in ``[VP, 0]``. On that interval
    ``g(VGS) = ID(VGS) + VGS/RS`` is monotonic increasing, so it has exactly
    one root -- the physical one. The second algebraic root of the quadratic
    (VGS < VP) is excluded by construction.

    Returns a dict with: vgsq_v, idq_ma, vdsq_v, vdsat_v, status, message.
    """
    if not all(math.isfinite(v) for v in (vdd_v, rd_kohm, rs_kohm, idss_ma, vp_v)):
        raise ValueError("VDD, RD, RS, IDSS and VP must be finite numbers")
    if vdd_v <= 0:
        raise ValueError("VDD must be positive (got %r V)" % vdd_v)
    if rd_kohm < 0:
        raise ValueError("RD cannot be negative (got %r kOhm)" % rd_kohm)
    if rs_kohm <= 0:
        raise ValueError("RS must be positive (got %r kOhm)" % rs_kohm)
    # Reuse the model's validation for VP and IDSS.
    transfer_current(idss_ma, vp_v, 0.0)

    def residual(vgs_v: float) -> float:
        return transfer_current(idss_ma, vp_v, vgs_v) + vgs_v / rs_kohm

    low, high = vp_v, 0.0  # residual(low) < 0, residual(high) > 0
    for _ in range(BISECTION_STEPS):
        mid = (low + high) / 2.0
        if residual(mid) > 0:
            high = mid
        else:
            low = mid

    vgsq_v = (low + high) / 2.0
    idq_ma = -vgsq_v / rs_kohm
    vdsq_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)
    vdsat_v = vgsq_v - vp_v  # VGS - VP, the saturation boundary for N-channel

    if vdsq_v >= vdsat_v:
        status = "VALID"
        message = "Q-point is in saturation (VDS >= VGS - VP)."
    else:
        status = "WARNING"
        message = (
            "WARNING: VDS < VGS - VP; Shockley saturation model not applicable "
            "(device is not in pinch-off/saturation)."
        )

    return {
        "vgsq_v": vgsq_v,
        "idq_ma": idq_ma,
        "vdsq_v": vdsq_v,
        "vdsat_v": vdsat_v,
        "status": status,
        "message": message,
    }
