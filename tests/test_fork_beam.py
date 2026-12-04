"""Milestone 1: beam solver verified against hand calculations."""

import pytest

from forkfea.beam import Frame, run_case, tube
from forkfea.params import load_loads, load_materials, load_params

E, NU = 100_000.0, 0.30


def cantilever(direction, n=8, od=31.8, wall=1.4, L=400.0, P=500.0):
    fr = Frame(E, NU, 4480)
    sec = tube(od, wall)
    ids = fr.add([0, 0, 0], [L, 0, 0], sec, "t", n=n)
    fr.fix(ids[0], range(6))
    f = [0, 0, 0, 0, 0, 0]
    f[direction] = P
    fr.load(ids[-1], f)
    fr.solve()
    return fr, ids, sec


@pytest.mark.parametrize("direction", [1, 2])
def test_cantilever_tip_deflection_and_stress(direction):
    P, L = 500.0, 400.0
    fr, ids, sec = cantilever(direction, P=P, L=L)
    I = sec.Iy
    delta = P * L**3 / (3 * E * I)
    assert fr.disp(ids[-1])[direction] == pytest.approx(delta, rel=1e-9)
    vm_root = max(fr.element_stress(0)[:2])
    sigma = P * L * sec.cy / I
    assert vm_root == pytest.approx(sigma, rel=1e-9)


def test_cantilever_axial_and_torsion():
    fr, ids, sec = cantilever(0, P=1000.0, L=400.0)
    assert fr.disp(ids[-1])[0] == pytest.approx(1000 * 400 / (E * sec.A), rel=1e-9)
    fr = Frame(E, NU, 4480)
    ids = fr.add([0, 0, 0], [400, 0, 0], sec, "t", n=4)
    fr.fix(ids[0], range(6))
    fr.load(ids[-1], [0, 0, 0, 1e5, 0, 0])
    fr.solve()
    G = E / (2 * (1 + NU))
    assert fr.u[6 * ids[-1] + 3] == pytest.approx(1e5 * 400 / (G * sec.J), rel=1e-9)


def test_fork_equilibrium_and_symmetry():
    M, Ld = load_materials(), load_loads()
    for variant in ("crowned", "unicrown"):
        P = load_params({"variant": variant})
        r = run_case(P, M.ti_cwsr, Ld, "braking")
        fr = r["fork"].frame
        fx = sum(v for (n, d), v in fr.loads.items() if d == 0)
        react_x = fr.react[0::6].sum()
        assert react_x == pytest.approx(-fx, rel=1e-4)  # rigid links make the stiffness matrix ill-conditioned
        uL, uR = fr.disp(r["fork"].axle["L"]), fr.disp(r["fork"].axle["R"])
        assert uL[0] == pytest.approx(uR[0], rel=1e-6)  # symmetric loading
        assert abs(uL[1] + uR[1]) < 1e-6


def test_fork_stiffer_blade_wall_deflects_less():
    M, Ld = load_materials(), load_loads()
    d = {}
    for w in (1.2, 1.4):
        P = load_params({"variant": "crowned", "blades.wall": w})
        d[w] = run_case(P, M.ti_cwsr, Ld, "braking")["axle_defl_mag"]
    assert d[1.4] < d[1.2]


def test_fork_blade_cantilever_lower_bound():
    """Axle deflection must exceed the blade-only cantilever deflection (the rest of the fork adds
    compliance)."""
    M, Ld = load_materials(), load_loads()
    P = load_params({"variant": "crowned"})
    r = run_case(P, M.ti_cwsr, Ld, "braking")
    sec = tube(P.blades.od, P.blades.wall)
    L = P.geometry.axle_to_crown
    blade_only = 500.0 * L**3 / (3 * M.ti_cwsr.E * sec.Iy)
    assert r["axle_defl_mag"] > blade_only


def test_disc_brake_loads_are_in_equilibrium():
    """The wheel is in equilibrium, so the fork's net applied force is just the ground/arm force (1000 N rearward):
    the axle carries Fb plus the opposite of the caliper force, the tab carries the caliper force."""
    import numpy as np

    P, M, Ld = load_params({"variant": "unicrown"}), load_materials(), load_loads()
    r = run_case(P, M.ti_cwsr, Ld, "disc_brake")
    net = r["applied"]["axle_force"] + r["applied"]["caliper_force"]
    assert np.allclose(net, [-Ld.cases.disc_brake.tyre_braking_force_N, 0, 0], atol=1e-6)
    assert r["applied"]["F_cal"] > 4000  # 1000 N x 368 mm / 72 mm
