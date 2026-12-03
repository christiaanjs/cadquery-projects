"""Tables / report writers."""

from __future__ import annotations

from pathlib import Path

from .beam import run_case
from .params import load_loads, load_materials, load_params

CASES = ("static_bending", "braking", "disc_brake")


def beam_rows(extra=None):
    M, Ld = load_materials(), load_loads()
    rows = []
    for variant, radii in (("crowned", [None]), ("unicrown", [90, 110, 130])):
        for wall in (1.2, 1.4):
            for R in radii:
                ov = {"variant": variant, "blades.wall": wall, **(extra or {})}
                if R:
                    ov["unicrown.bend_radius"] = R
                P = load_params(ov)
                for c in CASES:
                    r = run_case(P, M.ti_cwsr, Ld, c)
                    pk = r["peak_vm"]
                    rows.append(dict(
                        variant=variant, blade_wall=wall, bend_radius=R or "", case=c,
                        axle_defl_mm=r["axle_defl_mag"], steerer_vm=pk.get("steerer", 0),
                        crown_vm=pk.get("crown", 0), blade_vm=max(pk.get("blade", 0), pk.get("bend", 0)),
                        beam_mass_g=r["mass_kg"] * 1e3))
    return rows


def beam_table(out=None) -> str:
    rows = beam_rows()
    hdr = ("| variant | blade wall | bend R | load case | axle defl (mm) | steerer vM (MPa) | "
           "crown/junction vM (MPa) | blade vM (MPa) |\n|---|---|---|---|---|---|---|---|\n")
    body = "".join(
        f"| {r['variant']} | {r['blade_wall']} | {r['bend_radius']} | {r['case']} | {r['axle_defl_mm']:.2f} | "
        f"{r['steerer_vm']:.0f} | {r['crown_vm']:.0f} | {r['blade_vm']:.0f} |\n" for r in rows)
    txt = hdr + body
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(txt)
    return txt
