"""Command line entry point:  python -m forkfea <command>"""

from __future__ import annotations

import argparse
import sys


def _overrides(a) -> dict:
    o = {}
    if getattr(a, "variant", None):
        o["variant"] = a.variant
    if getattr(a, "blade_wall", None) is not None:
        o["blades.wall"] = a.blade_wall
    if getattr(a, "bend_radius", None) is not None:
        o["unicrown.bend_radius"] = a.bend_radius
    for kv in getattr(a, "set", None) or []:
        k, v = kv.split("=", 1)
        o[k] = v
    return o


def _common(p):
    p.add_argument("--variant", choices=["crowned", "unicrown"])
    p.add_argument("--blade-wall", type=float)
    p.add_argument("--bend-radius", type=float)
    p.add_argument("--set", action="append", metavar="KEY=VAL", help="override any params.yaml key, e.g. haz.width=8")


def cmd_beam(a):
    from .report import beam_table

    print(beam_table(a.out))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="forkfea", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("beam", help="Milestone 1: beam-model table for all variants / blade walls")
    p.add_argument("--out", default=None, help="write markdown table here")
    p.set_defaults(fn=cmd_beam)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
