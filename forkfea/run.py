"""Orchestration: one configuration (CAD -> mesh -> solve all load cases -> tables, plots)."""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pyvista as pv

from .beam import run_case as beam_case
from .cad import build_fork
from .mesh import Mesh, mesh_fork
from .params import load_loads, load_materials, load_params
from .render import VIEWS
from .solve import solve_case

CASES = ("static_bending", "braking", "disc_brake")


def tag_of(P) -> str:
    t = f"{P.variant}_w{P.blades.wall}"
    if P.variant == "unicrown":
        t += f"_R{int(P.unicrown.bend_radius)}"
    if P.variant == "unicrown" and P.unicrown.head_wall != 2.0:
        t += f"_hw{P.unicrown.head_wall:g}" if P.unicrown.head_wall > 0 else "_hwsolid"
    if P.preset:
        t += f"_{P.preset}"
    return t


def to_grid(mesh: Mesh) -> pv.UnstructuredGrid:
    cells = np.hstack([np.full((len(mesh.tets), 1), 4), mesh.tets[:, :4]]).ravel()
    return pv.UnstructuredGrid(cells, np.full(len(mesh.tets), pv.CellType.TETRA), mesh.nodes)


def through_wall_layers(mesh: Mesh, cad, n_az=24, n_pts=80) -> dict:
    """Number of tets crossed by radial lines through the blade wall (straight section, mid-length)."""
    L = cad.L
    A, d0, _ = L.side(+1)
    s_mid = 0.5 * (L.s_plug + (L.s_end if L.variant == "crowned" else L.s_end * 0.8))
    c = A + s_mid * d0
    e1 = np.cross(d0, [0, 1, 0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d0, e1)
    grid = to_grid(mesh)
    counts = []
    for phi in np.linspace(0, 2 * np.pi, n_az, endpoint=False):
        r = np.linspace(L.R_bi + 0.02, L.R_bo - 0.02, n_pts)
        pts = c + np.outer(r, np.cos(phi) * e1 + np.sin(phi) * e2)
        ids = np.array([grid.find_containing_cell(p) for p in pts])
        ids = ids[ids >= 0]
        counts.append(len(set(ids.tolist())))
    return dict(median=float(np.median(counts)), min=int(min(counts)), max=int(max(counts)))


def stress_plot(mesh: Mesh, vm_elem, path, clim, title):
    grid = to_grid(mesh)
    grid.cell_data["vM"] = vm_elem
    surf = grid.extract_surface(algorithm="dataset_surface")
    pl = pv.Plotter(off_screen=True, shape=(1, 2), window_size=(1500, 1100))
    pl.set_background("white")
    centre = np.array([0.0, 0.0, -20.0])
    for col, (focus, zoom) in enumerate(((None, 1.0), (centre, 3.2))):
        pl.subplot(0, col)
        pl.add_mesh(surf, scalars="vM", cmap="turbo", clim=clim, show_edges=False,
                    scalar_bar_args=dict(title="von Mises (MPa)", color="black", vertical=False,
                                         position_x=0.15, position_y=0.02, width=0.7) if col == 0 else None,
                    show_scalar_bar=(col == 0))
        d, up = VIEWS["iso"]
        pl.view_vector(tuple(d / np.linalg.norm(d)), viewup=up)
        pl.reset_camera()
        if focus is not None:
            pl.camera.focal_point = tuple(focus)
            pl.camera.position = tuple(focus + d / np.linalg.norm(d) * 260)
            pl.camera.zoom(zoom * 0.55)
        if col == 0:
            pl.add_text(title, font_size=9, color="black")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    pl.screenshot(str(path))
    pl.close()


def summarize(r: dict, mats):
    """Peak HAZ + body numbers from a solve result."""
    rows = r["table"]
    haz = [x for x in rows if x["region"].startswith("haz_")]
    body = next(x for x in rows if x["region"] == "body")
    bend = next((x for x in rows if x["region"] == "bend_outer"), None)
    hmax = max(haz, key=lambda x: x["peak_vm"]) if haz else None
    hs = [x for x in haz if x["peak_vm_hs"] is not None]
    hhs = max(hs, key=lambda x: x["peak_vm_hs"]) if hs else None
    return dict(haz_vm_hs=hhs["peak_vm_hs"] if hhs else None,
                haz_util_hs=max((x["util_hs"] for x in hs if x["util_hs"] is not None), default=None),
                body_vm=body["peak_vm"], body_util=body["utilisation"],
                haz_vm=hmax["peak_vm"] if hmax else None, haz_region=hmax["region"] if hmax else "",
                haz_util=max((x["utilisation"] for x in haz if x["utilisation"] is not None), default=None),
                bend_vm=bend["peak_vm"] if bend else None, bend_util=bend["utilisation"] if bend else None)


def _f(x, fmt):
    return "n/a" if x is None else format(x, fmt)


def run_config(overrides: dict, out_dir, cases=CASES, scale=1.0, material="ti", plots=True, verbose=True,
               keep_mesh=False):
    P = load_params(overrides)
    mats, loads = load_materials(), load_loads(P.test.bicycle_class)
    out_dir = Path(out_dir)
    tag = tag_of(P)
    wd = out_dir / "work" / tag
    t0 = time.time()
    cad = build_fork(P)
    mesh = mesh_fork(cad, wd, scale=scale)
    mat = mats.steel_4130 if material == "steel" else mats.ti_cwsr
    res = dict(tag=tag, params=dict(variant=P.variant, wall=P.blades.wall,
                                    bend_radius=(P.unicrown.bend_radius if P.variant == "unicrown" else None),
                                    head_wall=(P.unicrown.head_wall if P.variant == "unicrown" else None)),
               material=material, scale=scale, mesh=mesh.stats, bicycle_class=loads.bicycle_class,
               static_bending_N=loads.cases.static_bending.axle_force_N,
               through_wall=through_wall_layers(mesh, cad),
               mass_kg=cad.mass_kg(mat.density), mesh_s=time.time() - t0, cases={})
    for case in cases:
        s = solve_case(mesh, cad, mats, loads, case, wd / case, material=material)
        # Solver glitch guard (seen a few times: absurd stresses, 1e5 MPa, with normal displacements, in a case that
        # solves cleanly when repeated): braking is the static-bending load reversed, so it must reproduce it; and no
        # body peak of a physical run reaches 1e4 MPa. If either fails, solve again (up to twice).
        ref = res["cases"].get("static_bending") if case == "braking" else None
        for _ in range(2):
            vm = summarize(s, mats)["body_vm"]
            bad = vm > 1.0e4 or (ref is not None and abs(vm - ref["body_vm"]) > 0.02 * ref["body_vm"])
            if not bad:
                break
            if verbose:
                print(f"  {case}: implausible body peak {vm:.0f} MPa; solving again", flush=True)
            s = solve_case(mesh, cad, mats, loads, case, wd / case, material=material)
        b = beam_case(P, mat, loads, case)
        entry = dict(axle_defl_mm=s["axle_defl_mag"], axle_disp=s["axle_disp"].tolist(),
                     beam_defl_mm=b["axle_defl_mag"], beam_over_solid=b["axle_defl_mag"] / s["axle_defl_mag"],
                     table=s["table"], solve_s=s["solve_s"], **summarize(s, mats))
        entry["applied"] = {k: (np.asarray(v).tolist()) for k, v in s["applied"].items()}
        res["cases"][case] = entry
        if plots and material == "ti":
            stress_plot(mesh, s["vm_elem"], out_dir / "figures" / f"{tag}_{case}.png", (0, mats.ti_cwsr["yield"]),
                        f"{tag}  {case}  (clim 0..{mats.ti_cwsr['yield']} MPa)")
        if verbose:
            print(f"  {tag} {case}: axle {s['axle_defl_mag']:.2f} mm (beam {b['axle_defl_mag']:.2f}, "
                  f"ratio {entry['beam_over_solid']:.2f}); body {entry['body_vm']:.0f} MPa, "
                  f"HAZ {_f(entry['haz_vm'], '.0f')} MPa @ {entry['haz_region']} (util {_f(entry['haz_util'], '.2f')}); "
                  f"solve {s['solve_s']:.0f}s", flush=True)
    res["total_s"] = time.time() - t0
    (out_dir / "runs").mkdir(parents=True, exist_ok=True)
    (out_dir / "runs" / f"{tag}{'_steel' if material == 'steel' else ''}.json").write_text(
        json.dumps(res, indent=1, default=float))
    return (res, mesh, cad) if keep_mesh else res
