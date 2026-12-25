"""Milestone 3b: CalculiX .inp writer, ccx runner, result parser, per-region table."""

from __future__ import annotations

import os
import resource
import subprocess
import time
from pathlib import Path

import numpy as np

from .geometry import disc_tab
from .mesh import Mesh


def _write_ids(f, ids, per_line=12):
    ids = list(map(int, ids))
    for i in range(0, len(ids), per_line):
        f.write(", ".join(map(str, ids[i:i + per_line])) + "\n")


def surface_nodes(mesh: Mesh, name: str) -> np.ndarray:
    idx = mesh.tri_region.get(name, np.array([], int))
    if len(idx) == 0:
        raise RuntimeError(f"surface group {name!r} is empty - mesh classification failed")
    return np.unique(mesh.tris[idx].ravel())


def write_inp(mesh: Mesh, cad, mats, loads, case: str, path, material="ti") -> dict:
    """Write a CalculiX job. Returns metadata (ref node ids, applied loads)."""
    P, L = cad.P, cad.L
    path = Path(path)
    N = len(mesh.nodes)
    meta = {}
    with open(path, "w") as f:
        f.write(f"*HEADING\nfork {L.variant} {case}\n*NODE, NSET=NALL\n")
        for i, p in enumerate(mesh.nodes):
            f.write(f"{i + 1}, {p[0]:.6f}, {p[1]:.6f}, {p[2]:.6f}\n")
        # reference nodes
        ref_id = {}
        nxt = N + 1
        refs = {}
        for sign, name in ((+1, "dropout_left"), (-1, "dropout_right")):
            nd = surface_nodes(mesh, name)
            ctr = np.array([L.A[0], sign * np.mean(np.abs(mesh.nodes[nd][:, 1])), L.A[2]])
            refs[name] = (nd, ctr)
        for name, zb in (("steerer_lower_bearing", L.z_lb), ("steerer_upper_bearing", L.z_ub)):
            refs[name] = (surface_nodes(mesh, name), np.array([0.0, 0.0, zb]))
        tb = disc_tab(L)
        refs["disc_mount"] = (surface_nodes(mesh, "disc_mount"), tb["face"])
        for name, (_, ctr) in refs.items():
            ref_id[name] = (nxt, nxt + 1)
            f.write(f"{nxt}, {ctr[0]:.6f}, {ctr[1]:.6f}, {ctr[2]:.6f}\n")
            f.write(f"{nxt + 1}, {ctr[0]:.6f}, {ctr[1]:.6f}, {ctr[2]:.6f}\n")
            nxt += 2
        f.write("*ELEMENT, TYPE=C3D10, ELSET=EALL\n")
        for i, t in enumerate(mesh.tets):
            f.write(f"{i + 1}, " + ", ".join(str(int(x) + 1) for x in t) + "\n")
        # material per region
        mat_of = {}
        for ri, name in enumerate(mesh.region_names):
            mat_of[name] = "STEEL" if material == "steel" else ("CWSR" if name == "body" else "ANNEALED")
            f.write(f"*ELSET, ELSET=E_{name}\n")
            _write_ids(f, np.where(mesh.region == ri)[0] + 1)
        for oname, mask in mesh.overlay.items():
            f.write(f"*ELSET, ELSET=E_{oname}\n")
            _write_ids(f, np.where(mask)[0] + 1)
        mdefs = {"CWSR": mats.ti_cwsr, "ANNEALED": mats.ti_annealed, "STEEL": mats.steel_4130}
        for key in sorted(set(mat_of.values())):
            m = mdefs[key]
            f.write(f"*MATERIAL, NAME={key}\n*ELASTIC\n{m.E}, {m.nu}\n*DENSITY\n{m.density * 1e-12:.6e}\n")
        for name, key in mat_of.items():
            f.write(f"*SOLID SECTION, ELSET=E_{name}, MATERIAL={key}\n")
        # node sets + boundary conditions
        for name, (nd, _) in refs.items():
            f.write(f"*NSET, NSET=N_{name}\n")
            _write_ids(f, nd + 1)
        # Bearings = rigid rings on the steerer seat bands. The reference node (on the axis) is pinned in
        # x, y (and z at the lower bearing) while rotation stays free, i.e. the same idealisation as the beam
        # model.  Rotation about z (stem clamp) is held at the upper ring.
        lo, up = ref_id["steerer_lower_bearing"], ref_id["steerer_upper_bearing"]
        f.write(f"*BOUNDARY\n{lo[0]}, 1, 3\n{up[0]}, 1, 2\n{up[1]}, 3, 3\n")
        for name, (a, b) in ref_id.items():
            f.write(f"*RIGID BODY, NSET=N_{name}, REF NODE={a}, ROT NODE={b}\n")
        # loads
        cs = loads.cases[case]
        f.write("*STEP\n*STATIC\n*CLOAD\n")
        applied = {}
        if case in ("static_bending", "braking"):
            F = cs.axle_force_N * np.array(cs.axle_direction, float)
            for name in ("dropout_left", "dropout_right"):
                a = ref_id[name][0]
                for d in range(3):
                    if F[d]:
                        f.write(f"{a}, {d + 1}, {F[d] / 2:.6f}\n")
            applied["axle_force"] = F
        else:
            Fb = cs.tyre_braking_force_N
            Fc = Fb * P.wheel.torque_arm / cs.pad_effective_radius
            fc = Fc * tb["tangent"]  # force of the rotor on the caliper mount, i.e. on the fork
            # Equilibrium of the wheel: the fork's axle receives the arm / ground force (Fb rearward) AND the opposite
            # of the caliper force (the caliper pushes the rotor with -fc, the axle carries it). Without that second
            # term the fork would carry a net force of Fc (~5 kN) that only the headset could react.
            # The rotor sits on the disc (left) side, so the left dropout carries the whole -fc; the rearward Fb is shared.
            fa = np.array([-Fb, 0.0, 0.0]) - fc
            for name, share in (("dropout_left", np.array([-Fb / 2, 0.0, 0.0]) - fc), ("dropout_right", np.array([-Fb / 2, 0.0, 0.0]))):
                for d in range(3):
                    if abs(share[d]) > 1e-9:
                        f.write(f"{ref_id[name][0]}, {d + 1}, {share[d]:.6f}\n")
            for d in range(3):
                if abs(fc[d]) > 1e-9:
                    f.write(f"{ref_id['disc_mount'][0]}, {d + 1}, {fc[d]:.6f}\n")
            applied.update(axle_force=fa, caliper_force=fc, F_cal=Fc)
        ids = [ref_id["dropout_left"][0], ref_id["dropout_right"][0]]
        f.write("*NODE PRINT, NSET=NREF, TOTALS=NO\nU\n*EL PRINT, ELSET=EALL\nS\n*END STEP\n")
        f.write("*NSET, NSET=NREF\n" + ", ".join(map(str, ids)) + "\n")
    # NSET must precede *STEP: rewrite order
    txt = path.read_text()
    nref = f"*NSET, NSET=NREF\n{ids[0]}, {ids[1]}\n"
    txt = txt.replace("*STEP\n*STATIC", nref + "*STEP\n*STATIC", 1)
    txt = txt.replace("*END STEP\n*NSET, NSET=NREF\n" + f"{ids[0]}, {ids[1]}\n", "*END STEP\n")
    path.write_text(txt)
    meta.update(ref_id=ref_id, applied=applied, mat_of=mat_of)
    return meta


def run_ccx(inp: Path, threads=4, ccx="ccx") -> float:
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), CCX_NPROC_EQUATION_SOLVER=str(threads),
               CCX_NPROC_STIFFNESS_ASSEMBLY=str(threads), CCX_NPROC_RESULTS=str(threads))
    t = time.time()
    r = subprocess.run([ccx, "-i", inp.stem], cwd=inp.parent, env=env, capture_output=True, text=True)
    (inp.parent / f"{inp.stem}.log").write_text(r.stdout + "\n" + r.stderr)
    if r.returncode != 0 or "*ERROR" in r.stdout + r.stderr:
        raise RuntimeError(f"ccx failed ({r.returncode}); see {inp.stem}.log\n{(r.stdout + r.stderr)[-1500:]}")
    run_ccx.peak_rss_gb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1e6  # peak so far, all children
    return time.time() - t


def parse_dat(path: Path, n_elem: int):
    """Returns (ref displacements {node: (ux,uy,uz)}, ip stresses (n_elem, 4, 6))."""
    disp, ip = {}, None
    mode = None
    rows = []
    for line in path.read_text().splitlines():
        s = line.strip()
        if s.startswith("displacements"):
            mode = "u"
            continue
        if s.startswith("stresses"):
            mode = "s"
            continue
        if not s:
            continue
        parts = s.split()
        if mode == "u" and len(parts) == 4:
            disp[int(parts[0])] = np.array(parts[1:], float)
        elif mode == "s" and len(parts) == 8:
            rows.append(parts)
    arr = np.array(rows, float)
    nip = len(arr) // n_elem
    ip = arr[:, 2:].reshape(n_elem, nip, 6)
    return disp, ip


def von_mises(s: np.ndarray) -> np.ndarray:
    sxx, syy, szz, sxy, sxz, syz = (s[..., i] for i in range(6))
    return np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2) + 3 * (sxy**2 + sxz**2 + syz**2))


def region_table(mesh: Mesh, vm_elem: np.ndarray, mats, material="ti", toe_mm: float = 2.0) -> list[dict]:
    """vm_elem = max integration-point von Mises per element.  Peaks exclude the keep-out zone around
    constraints / load introduction (mesh.bc_zone); the raw peak over all elements is kept as peak_vm_all."""
    rows = []
    keep = ~mesh.bc_zone if mesh.bc_zone is not None else np.ones(len(vm_elem), bool)

    def yield_of(name):
        if material == "steel":
            return None
        return mats.ti_cwsr["yield"] if name == "body" else mats.ti_annealed["yield"]

    def row(name, m, ys):
        mk = m & keep
        if not mk.any():
            return None
        v = vm_elem[mk]
        pk = float(v.max())
        y = None if ys is None else (float(ys[mk][np.argmax(v)]) if hasattr(ys, "__len__") else float(ys))
        util = None if ys is None else float((v / (ys[mk] if hasattr(ys, "__len__") else ys)).max())
        hs = mk & (mesh.weld_dist >= toe_mm)
        pk_hs = float(vm_elem[hs].max()) if hs.any() else None
        util_hs = None
        if ys is not None and hs.any():
            util_hs = float((vm_elem[hs] / (ys[hs] if hasattr(ys, "__len__") else ys)).max())
        return dict(region=name, n_elem=int(mk.sum()), n_excluded=int((m & ~keep).sum()), peak_vm=pk,
                    peak_vm_all=float(vm_elem[m].max()), peak_vm_hs=pk_hs, util_hs=util_hs, yield_mpa=y,
                    utilisation=util)

    for ri, name in enumerate(mesh.region_names):
        r = row(name, mesh.region == ri, yield_of(name))
        if r:
            rows.append(r)
    for oname, mask in mesh.overlay.items():
        ys = None if material == "steel" else np.where(mesh.region == 0, mats.ti_cwsr["yield"],
                                                       mats.ti_annealed["yield"])
        r = row(oname, mask, ys)
        if r:
            rows.append(r)
    return rows


def solve_case(mesh: Mesh, cad, mats, loads, case: str, workdir, material="ti", threads=4) -> dict:
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    inp = workdir / f"{case}.inp"
    meta = write_inp(mesh, cad, mats, loads, case, inp, material)
    t_solve = run_ccx(inp, threads)
    disp, ip = parse_dat(workdir / f"{case}.dat", len(mesh.tets))
    vm_ip = von_mises(ip)
    vm_elem = vm_ip.max(axis=1)
    ref = [meta["ref_id"]["dropout_left"][0], meta["ref_id"]["dropout_right"][0]]
    u_ax = 0.5 * (disp[ref[0]] + disp[ref[1]])
    return dict(case=case, axle_disp=u_ax, axle_defl_mag=float(np.linalg.norm(u_ax)),
                table=region_table(mesh, vm_elem, mats, material, cad.P.post.toe_exclude_mm), vm_elem=vm_elem, solve_s=t_solve, peak_rss_gb=getattr(run_ccx, 'peak_rss_gb', None),
                applied=meta["applied"], disp_ref={k: disp[v[0]] for k, v in meta["ref_id"].items() if v[0] in disp})
