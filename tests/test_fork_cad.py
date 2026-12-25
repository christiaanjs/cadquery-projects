"""Milestone 2: CAD builds, matches the parameters, and exports STEP."""

import numpy as np
import pytest

from forkfea.cad import build_fork, export_step
from forkfea.params import load_materials, load_params


@pytest.fixture(scope="module", params=["crowned", "unicrown"])
def cad(request):
    return build_fork(load_params({"variant": request.param}))


def test_single_valid_solid(cad):
    assert cad.body.isValid()
    assert len(cad.body.Solids()) == 1
    assert cad.volume_mm3 > 0


def test_dimensions_follow_params(cad):
    P = cad.P
    bb = cad.body.BoundingBox()
    # steerer: cut length, top of the body
    assert bb.zmax == pytest.approx(cad.L.z_st, abs=1e-3)
    assert cad.L.z_st - cad.L.z_sb == pytest.approx(P.steerer.cut_length)
    # dropout plugs: flat inner faces hub_width apart; axle line at axle_to_crown below the seat plane
    pl, pr = cad.parts["dropout_L"].BoundingBox(), cad.parts["dropout_R"].BoundingBox()
    assert pl.ymin - pr.ymax == pytest.approx(P.geometry.hub_width, abs=1e-3)
    A = cad.L.A
    assert A[2] == pytest.approx(-P.geometry.axle_to_crown)
    assert A[0] == pytest.approx(P.geometry.offset)
    # tyre clearance at the blade inner surface
    assert cad.L.y_b - cad.L.R_bo >= P.geometry.tyre_width / 2 + P.geometry.tyre_clearance - 1e-9


def test_weld_lines_present(cad):
    names = set(cad.welds)
    assert {"blade_L_dropout", "blade_R_dropout", "tab_blade"} <= names
    if cad.L.variant == "crowned":
        assert {"steerer_crown", "blade_L_crown", "blade_R_crown"} <= names
    else:
        assert {"ring_steerer", "blade_L_head", "blade_R_head"} <= names


def test_wall_changes_volume():
    v = {w: build_fork(load_params({"variant": "crowned", "blades.wall": w})).volume_mm3 for w in (1.2, 1.4)}
    assert v[1.4] > v[1.2]


def test_bend_radius_changes_shape():
    z = {}
    for R in (90, 130):
        c = build_fork(load_params({"variant": "unicrown", "unicrown.bend_radius": R}))
        z[R] = c.L.s_end
    assert z[90] > z[130] or z[90] < z[130]  # different straight length
    assert z[90] != pytest.approx(z[130])


def test_step_export(tmp_path, cad):
    p = export_step(cad, tmp_path / "f.step")
    assert p.stat().st_size > 10_000
    import cadquery as cq

    back = cq.importers.importStep(str(p)).val()
    assert back.Volume() == pytest.approx(cad.volume_mm3, rel=1e-3)


def test_mass_is_reported(cad):
    m = cad.mass_kg(load_materials().ti_cwsr.density)
    assert 0.5 < m < 1.6  # sanity band only
    assert np.isfinite(m)


def test_tyre_section_is_outside_fea_body_and_placed_over_crown():
    from forkfea.cad import build_tyre

    P = load_params({"variant": "unicrown"})
    cad = build_fork(P)
    tyre = build_tyre(P, cad.L)
    assert "tyre_section" not in cad.parts
    bb = tyre.BoundingBox()
    # arc is centred on the wheel's x, top of tyre = axle height + bead seat radius + tyre width
    assert (bb.xmin + bb.xmax) / 2 == pytest.approx(P.geometry.offset, abs=1.0)
    top = -P.geometry.axle_to_crown + P.wheel.tyre_outer_diameter / 2
    assert bb.zmax == pytest.approx(top, abs=0.5)
    assert bb.ymax - bb.ymin == pytest.approx(P.geometry.tyre_width, abs=0.1)


def test_drawing_preset_dimensions():
    P = load_params({"variant": "unicrown"}, preset="drawing")
    assert P.preset == "drawing"
    cad = build_fork(P)
    assert cad.L.A[2] == pytest.approx(-410) and cad.L.A[0] == pytest.approx(55)
    assert cad.L.y_b == pytest.approx(136.2 / 2)
    assert cad.L.z_st - cad.L.z_sb == pytest.approx(346)
    assert cad.L.z_st == pytest.approx(300)   # drawing: 300 above the seat plane
    # hooded dropouts: 35 mm OD flange round the axle, a pair weighing about 56 g
    dl = cad.parts["dropout_L"].BoundingBox()
    assert dl.zmin == pytest.approx(cad.L.A[2] - 35 / 2 * cad.L.d0[2], abs=1.0)
    pair_g = 2 * cad.parts["dropout_L"].Volume() * 1e-9 * 4480 * 1e3
    assert 52 < pair_g < 60
    assert len(cad.body.Solids()) == 1


def test_dropout_styles_both_build():
    for style in ("hooded", "forged", "plug"):
        cad = build_fork(load_params({"variant": "unicrown", "dropout.style": style}))
        assert len(cad.body.Solids()) == 1 and "blade_L_dropout" in cad.welds


def test_hooded_dropout_weld_is_on_the_blade_surface():
    cad = build_fork(load_params({"variant": "unicrown"}))
    A, d0, _ = cad.L.side(+1)
    w = cad.welds["blade_L_dropout"]
    rel = w - A
    perp = rel - np.outer(rel @ d0, d0)
    assert np.allclose(np.linalg.norm(perp, axis=1), cad.L.R_bo, atol=1e-6)
    s_along = rel @ d0
    assert s_along.max() - s_along.min() > 10  # oblique rim: tall at the rear, short at the front
