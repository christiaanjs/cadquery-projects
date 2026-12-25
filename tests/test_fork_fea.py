"""Milestone 3: mesh classification, ccx input, and beam-vs-solid agreement (coarse mesh, slow)."""

import shutil

import numpy as np
import pytest

from forkfea.beam import run_case as beam_case
from forkfea.cad import build_fork
from forkfea.mesh import densify, mesh_fork
from forkfea.params import load_loads, load_materials, load_params
from forkfea.solve import solve_case, von_mises, write_inp

pytestmark = pytest.mark.skipif(shutil.which("ccx") is None, reason="CalculiX (ccx) not installed")


def test_densify_respects_jumps():
    pts = np.array([[0, 0, 0], [4, 0, 0], [100, 0, 0], [104, 0, 0]], float)
    d = densify(pts, 1.0, jump=6.0)
    assert len(d) == 4 + 3 + 3  # 3 inserted in each 4 mm gap, none across the 96 mm jump


def test_von_mises_uniaxial_and_shear():
    assert von_mises(np.array([100.0, 0, 0, 0, 0, 0])) == pytest.approx(100.0)
    assert von_mises(np.array([0, 0, 0, 50.0, 0, 0])) == pytest.approx(50.0 * np.sqrt(3))


@pytest.fixture(scope="module")
def crowned_coarse(tmp_path_factory):
    P = load_params({"variant": "crowned"})
    cad = build_fork(P)
    wd = tmp_path_factory.mktemp("mesh")
    return P, cad, mesh_fork(cad, wd, scale=1.8), wd


def test_mesh_volume_matches_cad_and_groups_exist(crowned_coarse):
    P, cad, mesh, wd = crowned_coarse
    assert mesh.stats["mesh_volume_mm3"] == pytest.approx(cad.volume_mm3, rel=0.01)
    for g in ("steerer_lower_bearing", "steerer_upper_bearing", "dropout_left", "dropout_right", "disc_mount"):
        assert len(mesh.tri_region[g]) > 0, g
    assert any(n.startswith("haz_") for n in mesh.region_names)
    import meshio

    m = meshio.read(wd / "fork.msh")
    names = set(m.field_data)
    assert {"body", "dropout_left", "dropout_right", "disc_mount", "steerer_lower_bearing",
            "steerer_upper_bearing"} <= names
    assert any(n.startswith("haz_") for n in names)


def test_haz_width_assignment(crowned_coarse):
    P, cad, mesh, wd = crowned_coarse
    from scipy.spatial import cKDTree

    from forkfea.mesh import densify

    pts = densify(cad.welds["steerer_crown"], 1.0)
    cen = mesh.centroids()
    d, _ = cKDTree(pts).query(cen)
    ri = mesh.region_names.index("haz_steerer_crown")
    inside = mesh.region == ri
    assert d[inside].max() <= P.haz.width + 1e-9


def test_inp_written(crowned_coarse, tmp_path):
    P, cad, mesh, wd = crowned_coarse
    meta = write_inp(mesh, cad, load_materials(), load_loads(), "disc_brake", tmp_path / "j.inp")
    txt = (tmp_path / "j.inp").read_text()
    assert "*RIGID BODY" in txt and "*ELASTIC" in txt and "C3D10" in txt
    assert meta["applied"]["F_cal"] > 0


def test_beam_matches_solid_within_15_percent(crowned_coarse):
    P, cad, mesh, wd = crowned_coarse
    M, Ld = load_materials(), load_loads()
    s = solve_case(mesh, cad, M, Ld, "braking", wd / "braking")
    b = beam_case(P, M.ti_cwsr, Ld, "braking")
    assert abs(b["axle_defl_mag"] / s["axle_defl_mag"] - 1) < 0.15


def test_min_jacobian_detects_inverted_tets():
    import numpy as np

    from forkfea.mesh import min_jacobian

    corners = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], float)
    mids = np.array([(corners[i] + corners[j]) / 2 for i, j in ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))])
    nodes = np.vstack([corners, mids])
    tets = np.arange(10)[None, :]
    assert min_jacobian(nodes, tets) == pytest.approx(1.0)  # det of the unit tet's linear map
    flipped = nodes.copy()
    flipped[[1, 2]] = flipped[[2, 1]]
    flipped[[4, 6]] = flipped[[6, 4]]  # swap corners 2<->3 and their mid-edge nodes: orientation reversed
    assert min_jacobian(flipped, tets) < 0
