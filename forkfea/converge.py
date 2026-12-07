"""Milestone 4: refine the mesh twice on one variant and compare peak HAZ stress."""

from __future__ import annotations

import json
from pathlib import Path

from .run import run_config


def converge(overrides: dict, out_dir: Path, scales, cases, tol=0.05):
    out_dir = Path(out_dir)
    levels = []
    for sc in scales:
        print(f"== mesh scale {sc}", flush=True)
        r = run_config(overrides, out_dir / "convergence_runs" / f"s{sc}", cases=cases, scale=sc, plots=False)
        levels.append(r)
    md = []
    a = md.append
    first = levels[0]
    a(f"Configuration: {first['tag']}.  Mesh scale multiplies every element size (smaller = finer); the finest level "
      "is the largest that fits in this machine's memory with the direct solver.\n")
    verdicts = []
    for case in cases:
        a(f"\n**{case}** - peak von Mises per region (MPa, outside the keep-out zone)\n")
        regions = [t["region"] for t in first["cases"][case]["table"]]
        hdr = "| level | scale | tets | axle defl. (mm) | " + " | ".join(r.removeprefix("haz_") for r in regions) + " | worst HAZ |"
        a(hdr)
        a("|" + "---|" * (hdr.count("|") - 1))
        for lv in levels:
            c = lv["cases"][case]
            by = {t["region"]: t["peak_vm"] for t in c["table"]}
            a(f"| {levels.index(lv)} | {lv['scale']} | {lv['mesh']['n_tets']} | {c['axle_defl_mm']:.3f} | "
              + " | ".join(f"{by.get(r, float('nan')):.0f}" for r in regions) + f" | {c['haz_vm']:.0f} |")
        # successive changes of the worst HAZ peak
        ch = []
        for i in range(1, len(levels)):
            p0, p1 = levels[i - 1]["cases"][case]["haz_vm"], levels[i]["cases"][case]["haz_vm"]
            ch.append((p1 - p0) / p0)
        d0, d1 = levels[-2]["cases"][case]["axle_defl_mm"], levels[-1]["cases"][case]["axle_defl_mm"]
        hs = [lv["cases"][case]["haz_vm_hs"] for lv in levels]
        a("\nHot-spot peak (HAZ, elements closer than `post.toe_exclude_mm` to the weld line left out): "
          + ", ".join(f"{x:.0f}" for x in hs) + " MPa; successive change "
          + ", ".join(f"{(hs[i] - hs[i - 1]) / hs[i - 1] * 100:+.1f}%" for i in range(1, len(hs))) + ".")
        a(f"\nChange in worst-HAZ peak between successive levels: {', '.join(f'{x * 100:+.1f}%' for x in ch)}; "
          f"axle deflection change last level: {(d1 - d0) / d0 * 100:+.2f}%.")
        # per-region change finest two levels
        worst = 0.0
        a("\nPer-region change, last refinement: " + ", ".join(
            f"{r.removeprefix('haz_')} "
            f"{(next(t['peak_vm'] for t in levels[-1]['cases'][case]['table'] if t['region'] == r) / next(t['peak_vm'] for t in levels[-2]['cases'][case]['table'] if t['region'] == r) - 1) * 100:+.1f}%"
            for r in regions if r.startswith("haz_")))
        for r in regions:
            if r.startswith("haz_"):
                p0 = next(t["peak_vm"] for t in levels[-2]["cases"][case]["table"] if t["region"] == r)
                p1 = next(t["peak_vm"] for t in levels[-1]["cases"][case]["table"] if t["region"] == r)
                worst = max(worst, abs(p1 / p0 - 1))
        verdicts.append((case, abs(ch[-1]), worst, abs(hs[-1] / hs[-2] - 1)))
    a("\n**Verdict (criterion: peak HAZ stress changes < 5% on the last refinement):**\n")
    for case, w, wr, whs in verdicts:
        ok = w < tol
        a(f"- {case}: raw worst-HAZ peak changed {w * 100:.1f}% -> {'PASS' if ok else 'FAIL'}; "
          f"largest single-band change {wr * 100:.1f}% -> {'PASS' if wr < tol else 'FAIL'}; "
          f"hot-spot HAZ peak changed {whs * 100:.1f}% -> {'PASS' if whs < tol else 'FAIL'}")
    txt = "\n".join(md) + "\n"
    (out_dir / "convergence.md").write_text(txt)
    (out_dir / "convergence.json").write_text(json.dumps(levels, indent=1, default=float))
    print(txt)
    return levels
