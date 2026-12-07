"""Load params.yaml / materials.yaml / loads.yaml with dotted-path overrides."""

from __future__ import annotations

import copy
from pathlib import Path
from types import SimpleNamespace

import yaml

CONFIG_DIR = Path(__file__).resolve().parent.parent / "fork"


class NS(SimpleNamespace):
    """Recursive attribute-access view of a dict (keeps the dict for dumping)."""

    def to_dict(self) -> dict:
        return {k: (v.to_dict() if isinstance(v, NS) else v) for k, v in vars(self).items()}

    def __getitem__(self, k):
        return getattr(self, k)


def _wrap(d):
    if isinstance(d, dict):
        return NS(**{k: _wrap(v) for k, v in d.items()})
    return d


def _coerce(text: str):
    return yaml.safe_load(text)


def load_yaml(name: str, config_dir: Path | None = None) -> dict:
    with open((config_dir or CONFIG_DIR) / name) as f:
        return yaml.safe_load(f)


def _flatten(d: dict, prefix: str = "") -> dict:
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(_flatten(v, f"{prefix}{k}."))
        else:
            out[f"{prefix}{k}"] = v
    return out


def load_params(overrides: dict | None = None, config_dir: Path | None = None,
                preset: str | None = None) -> NS:
    """overrides: {"blades.wall": 1.2, "variant": "crowned", ...}; ``preset`` names a file in
    fork/presets/ whose values are applied first (explicit overrides win)."""
    raw = copy.deepcopy(load_yaml("params.yaml", config_dir))
    overrides = dict(overrides or {})
    preset = overrides.pop("preset", None) or preset
    merged = {}
    if preset:
        merged.update(_flatten(load_yaml(f"presets/{preset}.yaml", config_dir)))
    merged.update(overrides or {})
    for key, val in merged.items():
        if val is None:
            continue
        node = raw
        parts = key.split(".")
        for p in parts[:-1]:
            node = node[p]
        if parts[-1] not in node:
            raise KeyError(f"unknown parameter {key!r}")
        node[parts[-1]] = _coerce(val) if isinstance(val, str) else val
    raw["preset"] = preset
    P = _wrap(raw)
    validate(P)
    return P


def validate(P: NS) -> None:
    if P.variant not in ("crowned", "unicrown"):
        raise ValueError(f"variant must be crowned|unicrown, got {P.variant!r}")
    if P.blades.wall >= P.blades.od / 2:
        raise ValueError("blade wall larger than radius")
    if P.blades.wall not in P.blades.wall_options:
        # allowed, but flagged: the brief lists 1.2 and 1.4 only
        print(f"note: blade wall {P.blades.wall} is not one of {P.blades.wall_options}")


def load_materials(config_dir: Path | None = None) -> NS:
    return _wrap(load_yaml("materials.yaml", config_dir))


def load_loads(bicycle_class: str | None = None, config_dir: Path | None = None) -> NS:
    """Load cases for one bicycle class (default: ``test.bicycle_class`` from params.yaml)."""
    raw = load_yaml("loads.yaml", config_dir)
    cls = bicycle_class or load_params(config_dir=config_dir).test.bicycle_class
    if cls not in raw["classes"]:
        raise ValueError(f"unknown bicycle class '{cls}' (choose from {', '.join(raw['classes'])})")
    for case in raw["cases"].values():
        if case.get("axle_force_N") == "from_class":
            case["axle_force_N"] = raw["classes"][cls]["static_bending_N"]
    raw["bicycle_class"] = cls
    return _wrap(raw)
