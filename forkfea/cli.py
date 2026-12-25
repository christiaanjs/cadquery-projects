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
    if getattr(a, "preset", None):
        o["preset"] = a.preset
    for kv in getattr(a, "set", None) or []:
        k, v = kv.split("=", 1)
        o[k] = v
    return o


def _common(p):
    p.add_argument("--variant", choices=["crowned", "unicrown"])
    p.add_argument("--blade-wall", type=float)
    p.add_argument("--bend-radius", type=float)
    p.add_argument("--preset", help="parameter preset from fork/presets/, e.g. drawing")
    p.add_argument("--set", action="append", metavar="KEY=VAL", help="override any params.yaml key, e.g. haz.width=8")


def cmd_beam(a):
    from .report import beam_table

    print(beam_table(a.out))


def _runs_dir(a):
    from pathlib import Path

    return Path(a.out)


def cmd_run(a):
    from .run import run_config

    ov = _overrides(a)
    cases = a.cases.split(",") if a.cases else None
    kw = dict(scale=a.scale, material=a.material)
    if cases:
        kw["cases"] = cases
    run_config(ov, _runs_dir(a), **kw)


def cmd_sweep(a):
    import itertools
    from pathlib import Path

    import yaml

    from .run import run_config

    out = Path(a.out)
    if a.combos:
        combos = yaml.safe_load(Path(a.combos).read_text())
    else:  # the matrix from the brief
        combos = [{"variant": "crowned", "blades.wall": w} for w in (1.2, 1.4)]
        combos += [{"variant": "unicrown", "blades.wall": w, "unicrown.bend_radius": R}
                   for w, R in itertools.product((1.2, 1.4), (90, 110, 130))]
    for i, ov in enumerate(combos, 1):
        print(f"[{i}/{len(combos)}] {ov}", flush=True)
        run_config(ov, out, scale=a.scale)
    if a.steel_ref:
        from .run import run_config as rc

        rc({"variant": "unicrown", "blades.wall": 1.4, "unicrown.bend_radius": 110}, out, scale=a.scale,
           material="steel", plots=False)
    cmd_report(a)


def cmd_report(a):
    import json
    from pathlib import Path

    from .report import write_report

    out = Path(a.out)
    conv = (out / "convergence.md").read_text() if (out / "convergence.md").exists() else None
    steel = None
    sp = out / "runs" / "unicrown_w1.4_R110_steel.json"
    if sp.exists():
        steel = json.loads(sp.read_text())
    print(write_report(out, conv, steel))


def cmd_converge(a):
    from pathlib import Path

    from .converge import converge

    converge(_overrides(a), Path(a.out), [float(x) for x in a.scales.split(",")], a.cases.split(","))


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
    p = sub.add_parser("run", help="Milestone 3: mesh + solve one configuration, print the per-region table")
    _common(p)
    p.add_argument("--cases", help="comma list: static_bending,braking,disc_brake (default all)")
    p.add_argument("--scale", type=float, default=1.0, help="mesh size multiplier (1.0 = params.yaml sizes)")
    p.add_argument("--material", choices=["ti", "steel"], default="ti")
    p.add_argument("--out", default="fork/results")
    p.set_defaults(fn=cmd_run)
    p = sub.add_parser("sweep", help="Milestone 5: parameter sweep -> results/summary.csv + report.md")
    p.add_argument("--combos", help="YAML list of override dicts; default is the matrix from the brief")
    p.add_argument("--scale", type=float, default=1.0)
    p.add_argument("--steel-ref", action="store_true", help="also run the 4130 steel reference")
    p.add_argument("--out", default="fork/results")
    p.set_defaults(fn=cmd_sweep)
    p = sub.add_parser("report", help="rebuild summary.csv / report.md from stored runs")
    p.add_argument("--out", default="fork/results")
    p.set_defaults(fn=cmd_report)
    p = sub.add_parser("converge", help="Milestone 4: mesh refinement study")
    _common(p)
    p.add_argument("--scales", default="1.8,1.4,1.0")
    p.add_argument("--cases", default="braking,disc_brake")
    p.add_argument("--out", default="fork/results")
    p.set_defaults(fn=cmd_converge)
    p = sub.add_parser("cad", help="Milestone 2: build CAD, export STEP, render previews")
    _common(p)
    p.add_argument("--out", default="fork/results")
    p.set_defaults(fn=cmd_cad)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
