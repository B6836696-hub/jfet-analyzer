"""Command-line interface for the JFET analyzer.

Run with: python -m src.cli <transfer|self-bias> [options]
Only formatting lives here; all physics is in jfet_model and self_bias.
"""

import argparse
import os
import sys

from src.jfet_model import transfer_curve
from src.self_bias import solve_self_bias


def _plot_transfer(
    points: list[tuple[float, float]],
    idss_ma: float,
    vp_v: float,
    path: str,
    q: dict | None = None,
) -> None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("Error: matplotlib is required for --plot (pip install matplotlib)", file=sys.stderr)
        raise SystemExit(2)

    vgs = [p[0] for p in points]
    ids = [p[1] for p in points]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(vgs, ids, color="#07766e", linewidth=2, marker="o", markersize=3)
    if q is not None:
        qvgs, qid = q["vgsq_v"], q["idq_ma"]
        ax.plot([qvgs, qvgs], [0, qid], color="#a65a2c", linestyle="--", linewidth=1.2)
        ax.plot([vp_v, qvgs], [qid, qid], color="#a65a2c", linestyle="--", linewidth=1.2)
        ax.plot(qvgs, qid, marker="o", markersize=9, color="#a65a2c",
                markeredgecolor="white", markeredgewidth=1.5, zorder=5,
                label="Q (self-bias)")
        ax.legend(loc="upper left")
    ax.axhline(0, color="#486275", linewidth=0.8)
    ax.axvline(0, color="#486275", linewidth=0.8)
    ax.set_xlabel(r"$V_{GS}$ (V)")
    ax.set_ylabel(r"$I_D$ (mA)")
    ax.set_title("N-channel JFET Transfer Characteristic (IDSS=%g mA, VP=%g V)" % (idss_ma, vp_v))
    ax.grid(True, linestyle="--", alpha=0.45)
    ax.set_xlim(min(vgs), max(vgs))
    ax.set_ylim(0, max(ids) * 1.08)
    fig.tight_layout()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("Plot written to %s" % path)


def _cmd_transfer(args: argparse.Namespace) -> None:
    points = transfer_curve(args.idss, args.vp, n_points=args.points)
    print("N-channel JFET transfer characteristic (Shockley model)")
    print("IDSS = %g mA, VP = %g V, valid range %g V <= VGS <= 0 V" % (args.idss, args.vp, args.vp))
    print()
    print("%10s | %10s" % ("VGS (V)", "ID (mA)"))
    print("-" * 23)
    for vgs, ids in points:
        print("%10.3f | %10.3f" % (vgs, ids))

    q = None
    if args.vdd is not None or args.rd is not None or args.rs is not None:
        if None in (args.vdd, args.rd, args.rs):
            raise ValueError("--vdd, --rd and --rs must be given together to mark Q on the plot")
        q = solve_self_bias(args.vdd, args.rd, args.rs, args.idss, args.vp)
        print()
        print("Q-point: IDQ = %.3f mA, VGSQ = %.3f V" % (q["idq_ma"], q["vgsq_v"]))
        print("Status: %s" % q["status"])
        print(q["message"])

    if args.plot:
        _plot_transfer(points, args.idss, args.vp, args.output, q)


def _cmd_self_bias(args: argparse.Namespace) -> None:
    result = solve_self_bias(args.vdd, args.rd, args.rs, args.idss, args.vp)
    print("N-channel JFET DC self-bias (units: V, kOhm, mA)")
    print("Inputs: VDD=%g V, RD=%g kOhm, RS=%g kOhm, IDSS=%g mA, VP=%g V"
          % (args.vdd, args.rd, args.rs, args.idss, args.vp))
    print()
    print("IDQ   = %.3f mA" % result["idq_ma"])
    print("VGSQ  = %.3f V" % result["vgsq_v"])
    print("VDSQ  = %.3f V" % result["vdsq_v"])
    print("VGS-VP= %.3f V" % result["vdsat_v"])
    print("Check: VGS = -ID*RS -> %.3f V (must match VGSQ)" % (-result["idq_ma"] * args.rs))
    print("Status: %s" % result["status"])
    print(result["message"])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jfet-analyzer", description="N-channel JFET DC analyzer")
    sub = parser.add_subparsers(dest="command", required=True)

    transfer = sub.add_parser("transfer", help="print the Shockley transfer curve")
    transfer.add_argument("--idss", type=float, required=True, help="IDSS in mA")
    transfer.add_argument("--vp", type=float, required=True, help="pinch-off voltage in V (negative)")
    transfer.add_argument("--points", type=int, default=41, help="number of samples (default 41)")
    transfer.add_argument("--vdd", type=float, help="supply voltage in V (mark Q on the plot)")
    transfer.add_argument("--rd", type=float, help="drain resistance in kOhm (with --vdd/--rs)")
    transfer.add_argument("--rs", type=float, help="source resistance in kOhm (with --vdd/--rd)")
    transfer.add_argument("--plot", action="store_true", help="write a transfer curve PNG")
    transfer.add_argument("--output", default="outputs/transfer_curve.png", help="PNG path")
    transfer.set_defaults(func=_cmd_transfer)

    bias = sub.add_parser("self-bias", help="solve the DC self-bias Q-point")
    bias.add_argument("--vdd", type=float, required=True, help="supply voltage in V")
    bias.add_argument("--rd", type=float, required=True, help="drain resistance in kOhm")
    bias.add_argument("--rs", type=float, required=True, help="source resistance in kOhm")
    bias.add_argument("--idss", type=float, required=True, help="IDSS in mA")
    bias.add_argument("--vp", type=float, required=True, help="pinch-off voltage in V (negative)")
    bias.set_defaults(func=_cmd_self_bias)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        args.func(args)
    except ValueError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
