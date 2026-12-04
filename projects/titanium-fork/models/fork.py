"""Parametric 3Al-2.5V titanium disc-brake fork (crowned / unicrown), built by forkfea.cad.

All dimensions live in fork/params.yaml; only the three knobs below are exposed here so the
site can publish variants.  Frame: steerer axis = +Z, origin at the crown-race seat plane,
+X forward, left blade (disc tab) = +Y.  Units: mm.  See fork/README.md for the FEA pipeline.
"""
from forkfea.cad import build_fork
from forkfea.params import load_materials, load_params

PARAMS = {"variant": "unicrown", "blade_wall": 1.4, "bend_radius": 110.0}

COLOURS = {
    "steerer": "#9aa3ad", "blade_L": "#b7bcc4", "blade_R": "#b7bcc4", "dropout_L": "#6b7782",
    "dropout_R": "#6b7782", "tab": "#c9893b", "crown": "#8b95a1", "plate": "#d6a24a",
    "race_ring": "#7a8591",
}


def build(variant, blade_wall, bend_radius):
    P = load_params({"variant": variant, "blades.wall": blade_wall, "unicrown.bend_radius": bend_radius})
    cad = build_fork(P)
    mass = cad.mass_kg(load_materials().ti_cwsr.density)
    print(f"{variant}: blade wall {blade_wall} mm" + (f", bend radius {bend_radius:g} mm" if variant == "unicrown" else ""))
    print(f"solid volume {cad.volume_mm3 / 1e3:.1f} cm3, Ti-3Al-2.5V mass {mass * 1e3:.0f} g")
    print(f"weld lines (HAZ +/-{P.haz.width:g} mm): {', '.join(cad.welds)}")
    for name, shape in cad.parts.items():
        show_object(shape, name=name, options={"color": COLOURS.get(name, "#9aa3ad")})


build(**PARAMS)
