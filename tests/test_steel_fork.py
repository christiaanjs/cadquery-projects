"""Steel twin-plate fork: geometry sanity checks (layout, no part overlaps, tyre clearance, mass)."""
import sys
from pathlib import Path

import pytest

MODELS = Path(__file__).resolve().parents[1] / "projects" / "steel-twin-plate-fork" / "models"


@pytest.fixture(scope="module")
def fork():
    sys.path.insert(0, str(MODELS))
    try:
        import _fork

        src = (MODELS / "fork.py").read_text().split("COLOURS")[0]
        ns: dict = {}
        exec(src, ns)  # PARAMS only (the rest needs the cqp loader's show_object)
        p = ns["PARAMS"]
        L, parts, _ = _fork.build_all(p)
        yield _fork, p, L, parts
    finally:
        sys.path.remove(str(MODELS))
        sys.modules.pop("_fork", None)


def test_layout_matches_brief(fork):
    _, p, L, _ = fork
    assert L.axle[1][0] == pytest.approx(p["offset"]) and L.axle[1][2] == pytest.approx(-p["axle_to_crown"])
    assert 7.5 < L.theta < 8.5
    assert L.blade_cut < p["blade_stock_len"]
    assert L.blade_cut - p["blade_taper_len"] > L.depth + 20  # oval section covers the crown


def test_no_overlaps_and_tyre_clearance(fork):
    import cadquery as cq

    _fork, p, L, parts = fork
    for a, b in [("steerer", "plate_top"), ("steerer", "plate_bottom"), ("blade_0", "plate_top"),
                 ("blade_0", "plate_bottom"), ("blade_1", "plate_top"), ("blade_1", "plate_bottom"),
                 ("dropout_left", "blade_0"), ("dropout_right", "blade_1")]:
        assert parts[a].intersect(parts[b]).Volume() < 0.01, (a, b)
    gap = _fork.tyre_full(p, L).distance(cq.Compound.makeCompound(list(parts.values())))
    assert gap >= p["tyre_clearance"] - 0.1


def test_mass_plausible(fork):
    _, p, _, parts = fork
    total = sum(s.Volume() for s in parts.values()) * 1e-9 * p["density"] * 1000
    assert 900 < total < 1300


def test_32in_tapered_variant(fork):
    import cadquery as cq

    _fork, p0, _, _ = fork
    p = dict(p0, axle_to_crown=462.0, offset=65.0, tyre_bead_dia=686.0, tyre_width=62.0, tyre_od=814.0,
             steerer_style="tapered", steerer_boss_r=28.0, blade_stock_len=480.0)
    L, parts, _ = _fork.build_all(p)
    assert L.depth == pytest.approx(50.0)
    assert L.blade_cut < p["blade_stock_len"]
    for a, b in [("steerer", "plate_top"), ("steerer", "plate_bottom"), ("blade_0", "plate_top"),
                 ("blade_1", "plate_bottom")]:
        assert parts[a].intersect(parts[b]).Volume() < 0.01, (a, b)
    gap = _fork.tyre_full(p, L).distance(cq.Compound.makeCompound(list(parts.values())))
    assert gap >= p["tyre_clearance"] - 0.1


def test_unicrown_variants(fork):
    import tomllib

    import cadquery as cq

    _fork, p0, _, _ = fork
    variants = {v["slug"]: v["params"] for v in tomllib.loads((MODELS.parent / "project.toml").read_text())["variants"]}
    for slug in ("uni-700c", "uni-32in"):
        p = dict(p0, **variants[slug])
        L, parts, _ = _fork.build_all(p)
        assert "crown_cone" in parts and "plate_top" not in parts
        assert _fork.round_blade_length(p, L) < p["blade_stock_len"]
        for b in ("blade_0", "blade_1"):
            for other in ("crown_cone", "steerer"):
                assert parts[b].intersect(parts[other]).Volume() < 1.0
        gap = _fork.tyre_full(p, L).distance(cq.Compound.makeCompound(list(parts.values())))
        assert gap >= p["tyre_clearance"] - 0.2
