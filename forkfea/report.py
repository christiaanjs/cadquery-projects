"""Tables / report writers.  Every number comes from stored run results (results/runs/*.json) or the beam code."""

from __future__ import annotations

import csv
import json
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


# ---------------------------------------------------------------------------------------------


def load_runs(results_dir, material="ti"):
    runs = []
    for p in sorted((Path(results_dir) / "runs").glob("*.json")):
        d = json.loads(p.read_text())
        if d.get("material", "ti") == material and "cases" in d:
            runs.append(d)

    def key(d):
        return (d["params"]["variant"], d["params"]["wall"], d["params"]["bend_radius"] or 0)

    return sorted(runs, key=key)


def write_summary_csvs(results_dir):
    results_dir = Path(results_dir)
    runs = load_runs(results_dir)
    cols = ["variant", "blade_wall", "bend_radius", "case", "mass_g", "axle_defl_solid_mm", "axle_defl_beam_mm",
            "beam_over_solid", "body_peak_vm", "body_util", "haz_peak_vm", "haz_peak_region", "haz_util",
            "haz_hotspot_vm", "haz_hotspot_util",
            "bend_outer_vm", "bend_outer_util", "n_tets", "mesh_scale", "elems_through_wall_median"]
    with open(results_dir / "summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in runs:
            p = r["params"]
            for case, c in r["cases"].items():
                w.writerow([p["variant"], p["wall"], p["bend_radius"] or "", case, f"{r['mass_kg'] * 1e3:.0f}",
                            f"{c['axle_defl_mm']:.3f}", f"{c['beam_defl_mm']:.3f}", f"{c['beam_over_solid']:.3f}",
                            f"{c['body_vm']:.1f}", f"{c['body_util']:.3f}", f"{c['haz_vm']:.1f}", c["haz_region"],
                            f"{c['haz_util']:.3f}", f"{c['haz_vm_hs']:.1f}", f"{c['haz_util_hs']:.3f}", "" if c["bend_vm"] is None else f"{c['bend_vm']:.1f}",
                            "" if c["bend_util"] is None else f"{c['bend_util']:.3f}", r["mesh"]["n_tets"],
                            r["scale"], r["through_wall"]["median"]])
    with open(results_dir / "regions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["variant", "blade_wall", "bend_radius", "case", "region", "n_elem", "n_excluded_near_bc",
                    "peak_vm_mpa", "peak_vm_incl_bc_zone_mpa", "hotspot_vm_mpa", "yield_mpa", "utilisation", "hotspot_utilisation"])
        for r in runs:
            p = r["params"]
            for case, c in r["cases"].items():
                for t in c["table"]:
                    w.writerow([p["variant"], p["wall"], p["bend_radius"] or "", case, t["region"], t["n_elem"],
                                t["n_excluded"], f"{t['peak_vm']:.1f}", f"{t['peak_vm_all']:.1f}",
                                "" if t["peak_vm_hs"] is None else f"{t['peak_vm_hs']:.1f}",
                                "" if t["yield_mpa"] is None else f"{t['yield_mpa']:.0f}",
                                "" if t["utilisation"] is None else f"{t['utilisation']:.3f}",
                                "" if t["util_hs"] is None else f"{t['util_hs']:.3f}"])
    return runs


def _label(r):
    p = r["params"]
    hw = p.get("head_wall")
    return (f"{p['variant']} t={p['wall']}" + (f" R={int(p['bend_radius'])}" if p["bend_radius"] else "")
            + ("" if hw in (None, 2.0) else (f" head={hw:g}" if hw > 0 else " head=solid"))
            + (" (drawing)" if "drawing" in r["tag"] else ""))


def write_report(results_dir, conv_md: str | None = None, steel: dict | None = None):
    results_dir = Path(results_dir)
    runs = write_summary_csvs(results_dir)
    classes = {r.get("bicycle_class") for r in runs} - {None}
    loads = load_loads(classes.pop() if len(classes) == 1 else None)
    L = []
    a = L.append
    a("# Titanium fork - variant comparison report\n")
    a("> **Loads are user-supplied and UNVERIFIED against ISO 4210-6.** The forces in `fork/loads.yaml` come from "
      "TBIS 4210-6:2025 as supplied by the project owner; they have not been checked against a licensed copy of "
      f"ISO 4210-6:2023. Bicycle class used: **{loads.bicycle_class}**. Pass/fail criteria (ISO 4210-2 cl. 4.9) are "
      "not applied. Use the tables to *compare variants*, not to judge compliance.\n")
    a("Linear elastic, welds modelled as bonded material, no residual stress, no fatigue assessment. "
      "Utilisation = peak von Mises / yield of the region's material (725 MPa CWSR, 485 MPa annealed HAZ). "
      "Peaks are integration-point values (not extrapolated) and exclude a keep-out zone around constraints "
      "and load introduction (`post.exclude_mm`); `regions.csv` also carries the raw peaks. The bonded weld toe is a "
      "stress singularity, so the *raw* HAZ peak keeps growing with mesh refinement (see Mesh convergence); the "
      "*hot-spot* peak additionally leaves out elements closer than `post.toe_exclude_mm` to the weld line.\n")
    a(f"Load cases ({loads.bicycle_class}): static_bending {loads.cases.static_bending.axle_force_N} N, "
      f"braking {loads.cases.braking.axle_force_N} N (assumed equal to static bending), disc_brake: "
      f"{loads.cases.disc_brake.tyre_braking_force_N} N rearward on the torque arm.\n")
    if not runs:
        a("_No runs found._\n")
    # ---- per case summary tables
    for case in CASES:
        a(f"\n## Summary - {case}\n")
        a("| configuration | mass (g) | axle defl. solid (mm) | beam (mm) | beam/solid | CWSR body peak (MPa) | util. | "
          "worst HAZ peak, raw (MPa) | HAZ band | HAZ util. | HAZ hot-spot peak (MPa) | hot-spot util. | "
          "bend_outer peak (MPa) | bend util. |")
        a("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in runs:
            c = r["cases"].get(case)
            if not c:
                continue
            bo = "" if c["bend_vm"] is None else f"{c['bend_vm']:.0f}"
            bu = "" if c["bend_util"] is None else f"{c['bend_util']:.2f}"
            a(f"| {_label(r)} | {r['mass_kg'] * 1e3:.0f} | {c['axle_defl_mm']:.2f} | {c['beam_defl_mm']:.2f} | "
              f"{c['beam_over_solid']:.2f} | {c['body_vm']:.0f} | {c['body_util']:.2f} | {c['haz_vm']:.0f} | "
              f"{c['haz_region'].removeprefix('haz_')} | {c['haz_util']:.2f} | {c['haz_vm_hs']:.0f} | "
              f"{c['haz_util_hs']:.2f} | {bo} | {bu} |")
    # ---- mesh info
    a("\n## Mesh\n")
    a("| configuration | tets (quadratic) | nodes | mean edge (mm) | min SICN | tets crossed by a radial line through the blade wall (median / min / max) |")
    a("|---|---|---|---|---|---|")
    for r in runs:
        m, t = r["mesh"], r["through_wall"]
        a(f"| {_label(r)} | {m['n_tets']} | {m['n_nodes']} | {m['mean_edge']:.2f} | {m['min_sicn']:.3f} | "
          f"{t['median']:.0f} / {t['min']} / {t['max']} |")
    # ---- stress plots
    a("\n## Stress plots (von Mises, colour scale 0 - 725 MPa; left whole fork, right crown close-up)\n")
    for case in CASES:
        a(f"\n### {case}\n")
        for r in runs:
            img = f"figures/{r['tag']}_{case}.png"
            if (results_dir / img).exists():
                a(f"**{_label(r)}**\n\n![{r['tag']} {case}]({img})\n")
    if steel:
        a("\n## Steel reference (4130, same geometry)\n")
        a("Same geometry in 4130 (E = 205 GPa); a real steel fork would use thinner walls, so this only shows the "
          "stiffness ratio.\n")
        a("| configuration | case | axle defl. (mm) | Ti axle defl. (mm) | steel/Ti | mass (g) |\n|---|---|---|---|---|---|")
        for case, v in steel["cases"].items():
            ti = next(r for r in runs if r["tag"] == steel["tag"])["cases"][case]["axle_defl_mm"]
            a(f"| {steel['tag']} | {case} | {v['axle_defl_mm']:.2f} | {ti:.2f} | {v['axle_defl_mm'] / ti:.2f} | "
              f"{steel['mass_kg'] * 1e3:.0f} |")
    if conv_md:
        a("\n## Mesh convergence\n")
        a(conv_md)
    # ---- appendix
    a("\n## Appendix - per-region peaks\n")
    a("Every region for every configuration and case: see `regions.csv`. Excerpt below.\n")
    for r in runs:
        for case, c in r["cases"].items():
            a(f"\n**{_label(r)} - {case}**\n")
            a("| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |")
            a("|---|---|---|---|---|---|---|")
            for t in c["table"]:
                a(f"| {t['region']} | {t['n_elem']} ({t['n_excluded']}) | {t['peak_vm']:.0f} | {t['peak_vm_all']:.0f} | "
                  f"{'' if t['peak_vm_hs'] is None else format(t['peak_vm_hs'], '.0f')} | "
                  f"{'' if t['yield_mpa'] is None else format(t['yield_mpa'], '.0f')} | "
                  f"{'' if t['utilisation'] is None else format(t['utilisation'], '.2f')} |")
    (results_dir / "report.md").write_text("\n".join(L) + "\n")
    return results_dir / "report.md"
