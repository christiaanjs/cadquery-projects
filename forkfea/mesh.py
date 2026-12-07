"""Milestone 3a: Gmsh meshing (quadratic tetrahedra) and region / boundary classification.

Pipeline:  STEP -> gmsh OCC import -> distance-based size field around weld lines -> tet10 mesh ->
classification in Python (HAZ bands, bend_outer, bearing / dropout / disc-mount faces) -> a final
.msh with named PHYSICAL GROUPS (volumes: body, haz_*, bend_outer overlay as a separate group;
surfaces: steerer_lower_bearing, steerer_upper_bearing, dropout_left, dropout_right, disc_mount).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import gmsh
import numpy as np
from scipy.spatial import cKDTree

from .cad import ForkCAD, export_step
from .geometry import disc_tab

GMSH_TO_CCX_TET10 = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]


def densify(pts: np.ndarray, spacing=1.0, jump=6.0) -> np.ndarray:
    """Insert points along consecutive samples (not across jumps between separate edges)."""
    if len(pts) < 2:
        return pts
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        d = np.linalg.norm(b - a)
        if 1e-9 < d < jump and d > spacing:
            n = int(np.ceil(d / spacing))
            out += [a + (b - a) * i / n for i in range(1, n)]
        out.append(b)
    return np.array(out)


@dataclass
class Mesh:
    nodes: np.ndarray  # (N,3)
    tets: np.ndarray  # (M,10) ccx node order, 0-based
    tris: np.ndarray  # (K,6) boundary triangles (gmsh order) 0-based
    tri_region: dict  # surface group name -> index array into tris
    region: np.ndarray  # (M,) int index into region_names (exclusive: body / haz_*)
    region_names: list
    overlay: dict  # name -> bool array (M,) e.g. bend_outer
    bc_zone: np.ndarray | None = None  # (M,) True near constraints / load introduction
    weld_dist: np.ndarray | None = None  # (M,) distance of the element centroid to the nearest weld line
    stats: dict = field(default_factory=dict)

    def tet_volume(self) -> np.ndarray:
        p = self.nodes[self.tets[:, :4]]
        return np.einsum("ij,ij->i", np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), p[:, 3] - p[:, 0]) / 6.0

    def centroids(self) -> np.ndarray:
        return self.nodes[self.tets[:, :4]].mean(axis=1)


def _classify_regions(cad: ForkCAD, centroids: np.ndarray):
    P, L = cad.P, cad.L
    w = P.haz.width
    names = ["body"]
    region = np.zeros(len(centroids), int)
    d_best = np.full(len(centroids), np.inf)
    for name, pts in cad.welds.items():
        dp = densify(pts, 1.0)
        d, _ = cKDTree(dp).query(centroids)
        m = (d <= w) & (d < d_best)
        if m.any() or True:
            names.append(f"haz_{name}")
            idx = len(names) - 1
            region[m] = idx
            d_best[m] = d[m]
    # drop empty groups
    used = sorted(set(region.tolist()) | {0})
    remap = {old: new for new, old in enumerate(used)}
    region = np.array([remap[r] for r in region])
    names = [names[i] for i in used]
    overlay = {}
    if L.variant == "unicrown":
        ob = np.zeros(len(centroids), bool)
        for sign in (+1, -1):
            _, d0, e_in = L.side(sign)
            Ps = L.arc_start(sign)
            rel = centroids - Ps
            u, v = rel @ d0, rel @ e_in
            rho = np.hypot(u, L.R_bend - v)
            th = np.arctan2(u, L.R_bend - v)
            # only the hollow part of the bend, outer half of the wall (outside the bend centreline)
            ob |= (th >= 0) & (th <= L.theta_bore) & (rho > L.R_bend) & (rho < L.R_bend + L.R_bo + 0.5) \
                & (np.abs(rel @ np.cross(d0, e_in)) <= L.R_bo + 0.5)
        overlay["bend_outer"] = ob
    return region, names, overlay, d_best


def _bc_zone(cad: ForkCAD, c: np.ndarray) -> np.ndarray:
    P, L = cad.P, cad.L
    ex = P.post.exclude_mm
    z = np.zeros(len(c), bool)
    rr = np.hypot(c[:, 0], c[:, 1])
    for zb in (L.z_lb, L.z_ub):
        z |= (np.abs(c[:, 2] - zb) <= P.bearings.width / 2 + ex) & (rr <= L.r_so + 0.5)
    ra = P.geometry.axle_diameter / 2
    for sign in (+1, -1):
        A = L.A * np.array([1, sign, 1])
        z |= (np.hypot(c[:, 0] - A[0], c[:, 2] - A[2]) <= ra + ex) & (np.abs(c[:, 1]) >= P.geometry.hub_width / 2 - 1)
    f = disc_tab(L)["face"]
    z |= np.linalg.norm(c - f, axis=1) <= P.disc.tab_height / 2 + ex
    return z


def _classify_surfaces(cad: ForkCAD, nodes, tris):
    P, L = cad.P, cad.L
    cen = nodes[tris[:, :3]].mean(axis=1)
    out = {}
    rr = np.hypot(cen[:, 0], cen[:, 1])
    on_steer = np.abs(rr - L.r_so) < 0.6
    hw = P.bearings.width / 2
    out["steerer_lower_bearing"] = np.where(on_steer & (np.abs(cen[:, 2] - L.z_lb) <= hw))[0]
    out["steerer_upper_bearing"] = np.where(on_steer & (np.abs(cen[:, 2] - L.z_ub) <= hw))[0]
    ra = P.geometry.axle_diameter / 2
    for sign, name in ((+1, "dropout_left"), (-1, "dropout_right")):
        A = L.A * np.array([1, sign, 1])
        dist = np.hypot(cen[:, 0] - A[0], cen[:, 2] - A[2])
        m = (np.abs(dist - ra) < 0.4) & (np.sign(cen[:, 1]) == sign) & (np.abs(cen[:, 1]) > P.geometry.hub_width / 2 - 1)
        out[name] = np.where(m)[0]
    tb = disc_tab(L)
    f = tb["face"]
    m = (np.abs(cen[:, 0] - f[0]) < 1e-3) & (np.abs(cen[:, 1] - f[1]) <= P.disc.tab_thickness_y / 2 + 1e-3) \
        & (np.abs(cen[:, 2] - f[2]) <= P.disc.tab_height / 2 + 1e-3)
    out["disc_mount"] = np.where(m)[0]
    return out


def min_jacobian(nodes: np.ndarray, tets: np.ndarray) -> float:
    """Smallest Jacobian determinant over the 4 integration points of every C3D10 element (ccx stops on <= 0)."""
    a, b = 0.1381966011250105, 0.5854101966249685
    pts = [(b, a, a), (a, b, a), (a, a, b), (a, a, a)]
    x = nodes[tets]  # (M,10,3)
    jmin = np.inf
    for xi, eta, zeta in pts:
        L = np.array([1 - xi - eta - zeta, xi, eta, zeta])
        # derivatives of the quadratic tet shape functions w.r.t. (xi, eta, zeta)
        dL = np.array([[-1, -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1]], float)  # dL_i / d(xi,eta,zeta)
        dN = np.zeros((10, 3))
        for i in range(4):
            dN[i] = (4 * L[i] - 1) * dL[i]
        for k, (i, j) in enumerate(((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3))):
            dN[4 + k] = 4 * (L[i] * dL[j] + L[j] * dL[i])
        J = np.einsum("ni,mnj->mij", dN, x)  # (M,3,3): rows = parametric direction
        jmin = min(jmin, float(np.linalg.det(J).min()))
    return jmin


def _mesh_child(cad, out_dir, scale, verbose, q):
    try:
        q.put(("ok", _mesh_fork(cad, out_dir, scale, verbose)))
    except Exception as exc:  # reported to the parent, which decides whether to retry
        q.put(("err", f"{type(exc).__name__}: {exc}"))


def mesh_fork(cad: ForkCAD, out_dir, scale: float = 1.0, verbose=False) -> Mesh:
    """Mesh the fork in a child process (gmsh's high-order optimiser can abort the whole process on sliver
    geometry). If the child dies, or gmsh rejects the surface mesh ("overlapping facets"), retry with the MeshAdapt (1)
    / Delaunay (2) surface algorithms and with a slightly different head element size (or global scale for the crowned
    fork). What was used is recorded in the mesh stats (algorithm_2d, size_head, attempts)."""
    import multiprocessing as mp_
    import queue

    mp = cad.P.mesh
    first, size0 = getattr(mp, "algorithm_2d", 6), getattr(mp, "size_head", None)
    ctx = mp_.get_context("fork")
    # (2D algorithm, head size offset, global scale factor) - gmsh's high-order optimiser aborts on some size combinations
    tries = [(first, 0.0, 1.0)] + [(first, d, 1.0) for d in (0.1, -0.1, 0.2, -0.2, 0.3)] + [(1, 0.0, 1.0), (2, 0.0, 1.0)]
    tries += [(first, 0.0, 1.03), (first, 0.0, 0.97), (first, 0.1, 1.06), (first, -0.1, 0.94), (1, 0.0, 1.03), (2, 0.0, 0.97)]
    last = "no attempt"
    try:
        for n, (alg, d, f) in enumerate(tries, 1):
            mp.algorithm_2d = alg
            sc = scale * f
            if d:
                if size0:
                    mp.size_head = size0 + d
                else:
                    sc = sc * (1 + d / 4)
            q = ctx.Queue()
            proc = ctx.Process(target=_mesh_child, args=(cad, out_dir, sc, verbose, q))
            proc.start()
            while True:  # a child that aborts never answers: stop waiting as soon as it is gone
                try:
                    kind, val = q.get(timeout=2)
                    break
                except queue.Empty:
                    if not proc.is_alive():
                        try:
                            kind, val = q.get(timeout=2)
                        except queue.Empty:
                            kind, val = "err", f"mesher died (exit code {proc.exitcode})"
                        break
            proc.join()
            if kind == "ok":
                cap = getattr(mp, "max_tets", None)
                if cap and len(val.tets) > cap:  # too big for the direct solver on this machine: try another variant
                    last = f"mesh has {len(val.tets)} tets (> mesh.max_tets {cap})"
                    continue
                val.stats.update(attempts=n, size_head=getattr(mp, "size_head", None))
                return val
            last = val
            if kind == "err" and not any(k in val for k in ("overlapping facets", "mesher died", "inverted element")):
                raise RuntimeError(val)
    finally:
        mp.algorithm_2d, mp.size_head = first, size0
    raise RuntimeError(f"gmsh could not mesh this geometry: {last}")


def _mesh_fork(cad: ForkCAD, out_dir, scale: float = 1.0, verbose=False) -> Mesh:
    """scale multiplies every element size (0.7 ~ one refinement level)."""
    P, L = cad.P, cad.L
    mp = P.mesh
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    step = export_step(cad, out_dir / "fork.step")

    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 1 if verbose else 0)
        gmsh.model.add("fork")
        gmsh.model.occ.importShapes(str(step))
        gmsh.model.occ.synchronize()
        size_far, size_weld = mp.size_far * scale, mp.size_weld * scale
        # refinement points: weld lines (+ bend centreline for the unicrown)
        pts = [densify(p, max(1.0, size_weld)) for p in cad.welds.values()]
        if L.variant == "unicrown":
            for sign in (+1, -1):
                pts.append(np.array([L.arc_point(t, sign) for t in np.linspace(0, L.theta_bore, 12)]))
        allp = np.vstack(pts)
        # thin out to <= 0.8*size_weld spacing using a KD-tree greedy filter
        keep = []
        tree_pts = []
        for p in allp:
            if not tree_pts or np.min(np.linalg.norm(np.array(tree_pts) - p, axis=1)) > 0.8 * size_weld:
                tree_pts.append(p)
                keep.append(p)
            if len(tree_pts) > 6000:
                break
        tags = [gmsh.model.occ.addPoint(*p) for p in keep]
        gmsh.model.occ.synchronize()
        f1 = gmsh.model.mesh.field.add("Distance")
        gmsh.model.mesh.field.setNumbers(f1, "PointsList", tags)
        f2 = gmsh.model.mesh.field.add("Threshold")
        gmsh.model.mesh.field.setNumber(f2, "InField", f1)
        gmsh.model.mesh.field.setNumber(f2, "SizeMin", size_weld)
        gmsh.model.mesh.field.setNumber(f2, "SizeMax", size_far)
        gmsh.model.mesh.field.setNumber(f2, "DistMin", mp.refine_dist)
        gmsh.model.mesh.field.setNumber(f2, "DistMax", mp.refine_dist * 3)
        bg = f2
        if L.variant == "unicrown" and getattr(mp, "size_head", None):
            # thin-walled head: resolve the shell (size_head ~ wall) over the head + race-seat spigot volume
            ro = P.unicrown.head_od / 2 + 1.0
            fb = gmsh.model.mesh.field.add("Box")
            gmsh.model.mesh.field.setNumber(fb, "VIn", mp.size_head * scale)
            gmsh.model.mesh.field.setNumber(fb, "VOut", size_far)
            for k, v in dict(XMin=-ro, XMax=ro, YMin=-ro, YMax=ro, ZMin=L.z_sb - 1.0,
                             ZMax=P.race_seat.height + 1.0, Thickness=6.0).items():
                gmsh.model.mesh.field.setNumber(fb, k, v)
            fm = gmsh.model.mesh.field.add("Min")
            gmsh.model.mesh.field.setNumbers(fm, "FieldsList", [f2, fb])
            bg = fm
        gmsh.model.mesh.field.setAsBackgroundMesh(bg)
        gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
        gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
        gmsh.option.setNumber("Mesh.Algorithm", getattr(mp, "algorithm_2d", 6))  # 6 = frontal-Delaunay 2D
        gmsh.option.setNumber("Mesh.Algorithm3D", 1)  # Delaunay
        gmsh.option.setNumber("Mesh.ElementOrder", mp.order)
        gmsh.option.setNumber("Mesh.HighOrderOptimize", getattr(mp, "high_order_optimize", 1))
        gmsh.option.setNumber("General.NumThreads", 1)  # reproducible meshes
        alg_used = getattr(mp, "algorithm_2d", 6)
        gmsh.model.mesh.generate(3)
        gmsh.model.mesh.setOrder(mp.order)

        ntags, ncoord, _ = gmsh.model.mesh.getNodes()
        order = np.argsort(ntags)
        ntags, ncoord = ntags[order], ncoord.reshape(-1, 3)[order]
        tag2idx = {int(t): i for i, t in enumerate(ntags)}
        # remove the isolated refinement points (they carry nodes but belong to no element)
        et, _, en = gmsh.model.mesh.getElements(3)
        tets_g = np.vstack([np.array(n).reshape(-1, 10) for t, n in zip(et, en) if t == 11])
        et2, _, en2 = gmsh.model.mesh.getElements(2)
        tris_g = np.vstack([np.array(n).reshape(-1, 6) for t, n in zip(et2, en2) if t == 9])
        q = gmsh.model.mesh.getElementQualities(gmsh.model.mesh.getElements(3)[1][0], "minSICN")
    finally:
        gmsh.finalize()

    used = np.unique(tets_g)
    remap = {int(t): i for i, t in enumerate(used)}
    nodes = ncoord[[tag2idx[int(t)] for t in used]]
    tets = np.vectorize(remap.get)(tets_g)[:, GMSH_TO_CCX_TET10]
    # surface triangles: keep only those whose nodes all exist in the tet mesh
    ok = np.all(np.isin(tris_g, used), axis=1)
    tris = np.vectorize(remap.get)(tris_g[ok])
    mesh = Mesh(nodes, tets, tris, {}, np.zeros(len(tets), int), ["body"], {})
    # fix orientation (positive volume)
    vol = mesh.tet_volume()
    neg = vol < 0
    if neg.any():
        t = mesh.tets
        # swap nodes 1<->2 and the matching mid-nodes (4:0-1, 5:1-2, 6:2-0, 8:1-3, 9:2-3)
        t[neg] = t[neg][:, [0, 2, 1, 3, 6, 5, 4, 7, 9, 8]]
        vol = mesh.tet_volume()
    assert (vol > 0).all(), "inverted tets remain"
    cen = mesh.centroids()
    mesh.region, mesh.region_names, mesh.overlay, mesh.weld_dist = _classify_regions(cad, cen)
    mesh.tri_region = _classify_surfaces(cad, nodes, tris)
    mesh.bc_zone = _bc_zone(cad, cen)
    h_edge = np.linalg.norm(nodes[tets[:, 0]] - nodes[tets[:, 1]], axis=1)
    jm = min_jacobian(nodes, tets)
    if jm <= 0:
        raise RuntimeError(f"inverted element in the quadratic mesh (min Jacobian {jm:.3g} mm3)")
    mesh.stats = dict(
        n_nodes=len(nodes), n_tets=len(tets), min_sicn=float(np.min(q)), mean_edge=float(h_edge.mean()),
        mesh_volume_mm3=float(vol.sum()), cad_volume_mm3=cad.volume_mm3, scale=scale,
        wall_over_edge=float(P.blades.wall / h_edge.mean()), algorithm_2d=int(alg_used),
    )
    write_msh(mesh, out_dir / "fork.msh")
    return mesh


def write_msh(mesh: Mesh, path):
    """Write the classified mesh with named physical groups (via gmsh discrete entities)."""
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.add("fork_classified")
        N = len(mesh.nodes)
        gmsh.model.addDiscreteEntity(3, 1)
        gmsh.model.mesh.addNodes(3, 1, list(range(1, N + 1)), mesh.nodes.ravel().tolist())
        # one discrete volume per region
        vols = {}
        for ri, name in enumerate(mesh.region_names):
            ids = np.where(mesh.region == ri)[0]
            if len(ids) == 0:
                continue
            ent = gmsh.model.addDiscreteEntity(3, 10 + ri)
            g2g = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]
            conn = (mesh.tets[ids][:, g2g] + 1).ravel().tolist()
            gmsh.model.mesh.addElementsByType(ent, 11, (ids + 1).tolist(), conn)
            vols[name] = ent
        for name, ent in vols.items():
            pg = gmsh.model.addPhysicalGroup(3, [ent])
            gmsh.model.setPhysicalName(3, pg, name)
        base = len(mesh.tets) + 1
        k = 0
        for name, idx in mesh.tri_region.items():
            if len(idx) == 0:
                continue
            ent = gmsh.model.addDiscreteEntity(2, 100 + k)
            conn = (mesh.tris[idx] + 1).ravel().tolist()
            gmsh.model.mesh.addElementsByType(ent, 9, list(range(base, base + len(idx))), conn)
            base += len(idx)
            pg = gmsh.model.addPhysicalGroup(2, [ent])
            gmsh.model.setPhysicalName(2, pg, name)
            k += 1
        gmsh.model.mesh.reclassifyNodes()  # nodes were added to one entity; assign them to their own
        gmsh.option.setNumber("Mesh.MshFileVersion", 4.1)
        gmsh.option.setNumber("Mesh.SaveAll", 0)
        gmsh.write(str(path))
    finally:
        gmsh.finalize()
