"""Command line entry point:  python -m forkfea <command>"""

from __future__ import annotations

import argparse
import sys


def _overrides(a) -> dict:
    o = {}
    if getattr(a, "variant", None):
        o["variant"] = a.variant
    if getattr(a, "blade_wall", None) is not None:
        o["blades.wall"] = a.blade_wall
    if getattr(a, "bend_radius", None) is not None:
        o["unicrown.bend_radius"] = a.bend_radius
    for kv in getattr(a, "set", None) or []:
        k, v = kv.split("=", 1)
        o[k] = v
    return o


def _common(p):
    p.add_argument("--variant", choices=["crowned", "unicrown"])
    p.add_argument("--blade-wall", type=float)
    p.add_argument("--bend-radius", type=float)
    p.add_argument("--set", action="append", metavar="KEY=VAL", help="override any params.yaml key, e.g. haz.width=8")


def cmd_beam(a):
    from .report import beam_table

    print(beam_table(a.out))


def cmd_cad(a):
    from pathlib import Path

    from .cad import build_fork, export_step
    from .params import load_materials, load_params
    from .render import preview

    out = Path(a.out)
    M = load_materials()
    for v in ([a.variant] if a.variant else ["crowned", "unicrown"]):
        ov = _overrides(a)
        ov["variant"] = v
        P = load_params(ov)
        cad = build_fork(P)
        step = export_step(cad, Path("fork/build") / v / "fork.step")
        imgs = preview(cad, out / f"cad_{v}.png", views=("iso", "side"), title=f"{v} (welds in red)")
        print(f"{v}: valid={cad.body.isValid()} volume={cad.volume_mm3 / 1e3:.1f} cm3 "
              f"mass={cad.mass_kg(M.ti_cwsr.density) * 1e3:.0f} g  weld lines: {', '.join(cad.welds)}")
        print(f"  STEP: {step}\n  previews: {', '.join(str(i) for i in imgs)}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="forkfea", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("beam", help="Milestone 1: beam-model table for all variants / blade walls")
    p.add_argument("--out", default=None, help="write markdown table here")
    p.set_defaults(fn=cmd_beam)
    p = sub.add_parser("cad", help="Milestone 2: build CAD, export STEP, render previews")
    _common(p)
    p.add_argument("--out", default="fork/results")
    p.set_defaults(fn=cmd_cad)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
