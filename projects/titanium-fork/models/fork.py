"""Parametric 3Al-2.5V titanium disc-brake fork (crowned / unicrown), built by forkfea.cad.

All dimensions live in fork/params.yaml; only the three knobs below are exposed here so the
site can publish variants.  Frame: steerer axis = +Z, origin at the crown-race seat plane,
+X forward, left blade (disc tab) = +Y.  Units: mm.  See fork/README.md for the FEA pipeline.
"""
from forkfea.cad import build_fork, build_tyre
from forkfea.params import load_materials, load_params

PARAMS = {"variant": "unicrown", "blade_wall": 1.4, "bend_radius": 110.0, "preset": ""}

COLOURS = {
    "steerer": "#9aa3ad", "blade_L": "#b7bcc4", "blade_R": "#b7bcc4", "dropout_L": "#6b7782",
    "dropout_R": "#6b7782", "tab": "#c9893b", "crown": "#8b95a1", "head": "#d6a24a",
    "race_ring": "#7a8591", "tyre_section": "#2b2b2b",
}


def build(variant, blade_wall, bend_radius, preset=""):
    P = load_params({"variant": variant, "blades.wall": blade_wall, "unicrown.bend_radius": bend_radius},
                    preset=preset or None)
    cad = build_fork(P)
    mass = cad.mass_kg(load_materials().ti_cwsr.density)
    if preset:
        print(f"preset '{preset}' (fork/presets/{preset}.yaml): axle-to-crown {P.geometry.axle_to_crown:g}, offset {P.geometry.offset:g}")
    print(f"{variant}: blade wall {blade_wall} mm" + (f", bend radius {bend_radius:g} mm" if variant == "unicrown" else ""))
    print(f"solid volume {cad.volume_mm3 / 1e3:.1f} cm3, Ti-3Al-2.5V mass {mass * 1e3:.0f} g")
    print(f"weld lines (HAZ +/-{P.haz.width:g} mm): {', '.join(cad.welds)}")
    # "blade": a front view (looking from ahead along the steerer's forward axis, tilted by the blade
    # rake) with the straight blades exactly vertical on screen, i.e. on-axis with the blades.
    # direction is perpendicular to the blade axis d0 and to Y; screen-up is d0.
    if "add_view" in globals():
        d0 = cad.L.d0
        add_view("blade", direction=(d0[2], 0.0, -d0[0]), up=tuple(d0), label="Front, aligned with blades")
    for name, shape in cad.parts.items():
        show_object(shape, name=name, options={"color": COLOURS.get(name, "#9aa3ad")})
    # Tyre section over the crown: clearance view only, never part of the FEA body/mesh.
    tyre = build_tyre(P, cad.L)
    overlap = tyre.intersect(cad.body).Volume()
    if overlap > 1e-3:
        print(f"TYRE CLEARANCE: INTERFERENCE, tyre section overlaps the fork by {overlap:.0f} mm3")
    else:
        print(f"TYRE CLEARANCE: min gap tyre -> fork {tyre.distance(cad.body):.1f} mm")
    show_object(tyre, name="tyre_section", options={"color": COLOURS["tyre_section"], "alpha": 0.35})


build(**PARAMS)
