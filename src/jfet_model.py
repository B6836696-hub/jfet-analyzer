"""N-channel JFET DC transfer model (idealised Shockley model).

Unit convention: ID in mA, VGS/VP in V. Do not mix with SI units.
"""

import math


def transfer_current(idss_ma: float, vp_v: float, vgs_v: float) -> float:
    """Return drain current in mA for the given VGS.

    Valid for VP <= VGS <= 0 with VP < 0. VGS <= VP is cutoff (~0 mA).
    VGS > 0 is outside the scope of this lab (gate junction forward bias)
    and is rejected rather than silently computed.
    """
    if not all(math.isfinite(v) for v in (idss_ma, vp_v, vgs_v)):
        raise ValueError("IDSS, VP and VGS must be finite numbers")
    if vp_v >= 0:
        raise ValueError("VP must be negative for an N-channel JFET (got %r V)" % vp_v)
    if idss_ma <= 0:
        raise ValueError("IDSS must be positive (got %r mA)" % idss_ma)
    if vgs_v > 0:
        raise ValueError("VGS > 0 is outside this lab's model scope (got %r V)" % vgs_v)
    if vgs_v <= vp_v:
        return 0.0
    return idss_ma * (1.0 - vgs_v / vp_v) ** 2


def transfer_curve(
    idss_ma: float, vp_v: float, n_points: int = 41
) -> list[tuple[float, float]]:
    """Return ``[(VGS_V, ID_mA), ...]`` from VP to 0 inclusive."""
    if n_points < 2:
        raise ValueError("n_points must be at least 2 (got %r)" % n_points)
    step = (0.0 - vp_v) / (n_points - 1)
    # Clamp the final sample to exactly 0.0: repeated addition can otherwise
    # overshoot into a tiny positive float (~2e-16) and trigger the VGS > 0
    # rejection even though the user never entered a positive voltage.
    samples = [min(0.0, vp_v + i * step) for i in range(n_points)]
    samples[-1] = 0.0
    return [
        (vgs, transfer_current(idss_ma, vp_v, vgs)) for vgs in samples
    ]
