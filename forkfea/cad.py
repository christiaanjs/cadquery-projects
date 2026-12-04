"""Milestone 2: parametric CAD (CadQuery) for both crown variants.

build_fork(P) -> ForkCAD with the fused solid, the individual parts, weld-line polylines and the
analytic region definitions the mesher needs.  Everything derives from the Layout / params.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import cadquery as cq
import numpy as np

from .geometry import Layout, disc_tab, make_layout

V = lambda p: cq.Vector(*[float(x) for x in p])  # noqa: E731
Z = np.array([0.0, 0, 1])
Y = np.array([0.0, 1, 0])


def cyl(p0, d, r, h):
    return cq.Solid.makeCylinder(r, h, V(p0), V(d))


def box(c, size):
    c, size = np.asarray(c, float), np.asarray(size, float)
    return cq.Solid.makeBox(*size, V(c - size / 2))


def revolve_circle(centre, normal, r, axis_pt, axis_dir, deg):
    w = cq.Wire.makeCircle(r, V(centre), V(normal))
    return cq.Solid.revolve(w, [], deg, V(axis_pt), V(np.asarray(axis_pt) + axis_dir))


def fuse(*shapes):
    r = shapes[0]
    for s in shapes[1:]:
        r = r.fuse(s)
    return r.clean()


@dataclass
class ForkCAD:
    P: object
    L: Layout
    body: cq.Shape
    parts: dict
    welds: dict  # name -> (N,3) polyline points
    volume_mm3: float
    notes: list = field(default_factory=list)

    def mass_kg(self, density_kg_m3: float) -> float:
        return self.volume_mm3 * 1e-9 * density_kg_m3


# ------------------------------------------------------------------------------------------


def _steerer(L: Layout):
    st = L.P.steerer
    outer = cyl([0, 0, L.z_sb], Z, L.r_so, L.z_st - L.z_sb)
    r0, r1 = L.r_so - st.wall_lower, L.r_so - st.wall_upper
    pts = [(0, L.z_sb - 1), (r0, L.z_sb - 1), (r0, L.z_sb + st.lower_len),
           (r1, L.z_sb + st.lower_len + st.taper_len), (r1, L.z_st + 1), (0, L.z_st + 1)]
    bore = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return outer, bore


def _halfspace_y(sign, y0, big=1200.0):
    """Huge box occupying y >= y0 (sign=+1) or y <= -y0 (sign=-1); generous in x and z."""
    c = np.array([0.0, sign * (y0 + big / 2), -big / 4])
    return box(c, [big, big, big])


def _dropout_body(L: Layout, A, d0):
    """Dropout before the inner-face and axle-bore cuts."""
    dp = L.P.dropout
    if dp.style == "plug":
        return cyl(A - dp.below_axle * d0, d0, L.R_bo, L.s_plug + dp.below_axle)
    if dp.style == "hooded":
        return _hooded_dropout(L, A, d0)
    if dp.style != "forged":
        raise ValueError(f"dropout.style must be 'forged', 'hooded' or 'plug', not {dp.style!r}")
    # forged: funnel flaring to the weld land (top_diameter) where the blade butts on (weld line = blade-OD
    # circle on the flat top face), over a round boss of boss_diameter whose axis is the axle (side view: a circle
    # round the axle). The boss is a cylinder, not a sphere: sphere poles/seams upset the mesher.
    r_boss, r_top = dp.boss_diameter / 2, dp.top_diameter / 2
    # the cone starts a little inside the boss radius so cone and boss meet at a real angle (tangent surfaces
    # make sliver tets that break the high-order mesh optimiser)
    cone = cq.Solid.makeCone(r_boss - 2.0, r_top, L.s_plug, V(A), V(d0))
    sign = 1 if A[1] > 0 else -1
    y_in = L.P.geometry.hub_width / 2 - 1.0
    y_out = abs(A[1]) + r_boss
    boss = cyl([A[0], sign * y_in, A[2]], sign * Y, r_boss, y_out - y_in)
    return fuse(cone, boss)


def _hood_geom(L: Layout):
    """Sleeve rim plane of the hooded dropout: (normal m, tan of cut angle, rim-centre distance along d0)."""
    dp = L.P.dropout
    th = np.radians(dp.hood_cut_angle)
    d0 = L.d0
    f = np.array([np.cos(L.alpha), 0.0, np.sin(L.alpha)])  # forward, perpendicular to d0, in the XZ plane
    m = np.cos(th) * d0 + np.sin(th) * f
    return m, f, L.s_plug + dp.hood_length


def _hooded_dropout(L: Layout, A, d0):
    """Hooded dropout (like the machined titanium 'hooded' disc dropouts): a thin axle flange (Ø hood_od, thickness
    flange_thickness, inner face at the hub width) plus a thin sleeve (outer Ø hood_od) that wraps the blade end, cut
    obliquely so it is a hood that is tallest at the rear. The blade tube starts at s_plug and is bonded inside the
    sleeve; the weld is the rim of the sleeve on the blade OD. Axle bore and flat inner face are cut by the caller."""
    dp = L.P.dropout
    r_h = dp.hood_od / 2
    sign = 1 if A[1] > 0 else -1
    y_in = L.P.geometry.hub_width / 2 - 1.0
    plate = cyl([A[0], sign * y_in, A[2]], sign * Y, r_h, dp.flange_thickness + 1.0)
    m, f, s_rim = _hood_geom(L)
    th = np.radians(dp.hood_cut_angle)
    h_max = s_rim + r_h * np.tan(th) + 1.0 - L.s_plug
    sleeve = cyl(A + L.s_plug * d0, d0, r_h, h_max).cut(cyl(A + (L.s_plug - 1) * d0, d0, L.R_bo - 0.5, h_max + 2))
    P0 = A + s_rim * d0
    wp = cq.Workplane(cq.Plane(origin=tuple(P0), xDir=tuple(f), normal=tuple(m))).rect(300, 300).extrude(200)
    return fuse(plate, sleeve.cut(wp.val()))


def hood_rim_pts(L: Layout, A, d0, n=72):
    """Weld line: where the oblique sleeve rim meets the blade OD (ellipse)."""
    m, f, s_rim = _hood_geom(L)
    e1 = np.cross(d0, [0, 1, 0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d0, e1)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    off = L.R_bo * (np.outer(np.cos(t), e1) + np.outer(np.sin(t), e2))
    s = s_rim - (off @ m) / (d0 @ m)
    return A + off + np.outer(s, d0)


def _blade(L: Layout, sign: int):
    """Returns (outer_solid_without_bore, hollow_blade, plug)."""
    P = L.P
    A, d0, e_in = L.side(sign)
    R_bo, R_bi = L.R_bo, L.R_bi
    s_plug, s_end = L.s_plug, L.s_end
    hub2 = P.geometry.hub_width / 2

    outer_parts = [cyl(A + s_plug * d0, d0, R_bo, s_end - s_plug)]
    bore_parts = [cyl(A + s_plug * d0, d0, R_bi, s_end - s_plug)]
    if L.variant == "unicrown":
        Ps = L.arc_start(sign)
        R = L.R_bend
        C = Ps + R * e_in
        n = np.cross(d0, e_in)
        outer_parts.append(revolve_circle(Ps, d0, R_bo, C, n, np.degrees(L.beta)))
        e_out = -e_in
        bore_parts.append(revolve_circle(Ps + L.delta * e_out, d0, R_bi, C, n, np.degrees(L.theta_bore)))
        T = L.arc_tangent(L.beta, sign)
        Pe = L.arc_point(L.beta, sign)
        ext = R_bo / np.tan(L.beta) + 4.0
        outer_parts.append(cyl(Pe - 0.0 * T, T, R_bo, ext))
        outer = fuse(*outer_parts).intersect(_halfspace_y(sign, L.y_end))
    else:
        outer = fuse(*outer_parts)
    bore = fuse(*bore_parts) if len(bore_parts) > 1 else bore_parts[0]
    hollow = outer.cut(bore)

    plug = _dropout_body(L, A, d0)
    plug = plug.cut(_halfspace_y(-sign, -hub2))  # flat inner face at the hub width
    a0 = np.array([A[0], sign * (hub2 - 2.0), A[2]])
    axle = cyl(a0, sign * Y, P.geometry.axle_diameter / 2, 60)
    plug = plug.cut(axle)
    return outer, hollow, plug


def _crowned(L: Layout):
    P, c = L.P, L.P.crowned
    bw, h_c, y_b = c.boss_wall, c.crown_height, L.y_b
    boss_s = cyl([0, 0, -h_c], Z, L.r_so + bw, h_c)
    seat = cyl([0, 0, 0], Z, P.race_seat.od / 2, P.race_seat.height)
    bridge = box([0, 0, -h_c / 2], [c.bridge_depth, 2 * y_b, h_c])
    slab = box([0, 0, -h_c / 2], [400, 400, h_c])
    bosses, sockets = [], []
    for sign in (+1, -1):
        A, d0, _ = L.side(sign)
        s_a = (-h_c - 2 - A[2]) / d0[2]
        boss = cyl(A + s_a * d0, d0, L.R_bo + bw, 2 * h_c / d0[2] + 10).intersect(slab)
        bosses.append(boss)
        sockets.append(cyl(A + s_a * d0, d0, L.R_bo, L.s_end - s_a + 5))
    crown = fuse(boss_s, seat, bridge, *bosses)
    for s in sockets:
        crown = crown.cut(s)
    return crown


def _wheel_torus(P, L: Layout, tube_r: float, half_angle: float = 40.0) -> cq.Shape:
    """Segment of a torus round the tyre centreline (wheel centre above the axle, axis along Y): the tyre
    section for ``tube_r = tyre_width / 2``, or the tyre clearance envelope for a larger tube radius."""
    R = P.wheel.tyre_outer_diameter / 2 - P.geometry.tyre_width / 2
    seg = (cq.Workplane("XY").center(R, 0).circle(tube_r)
           .revolve(2 * half_angle, (-R, 0, 0), (-R, 1, 0)).val())
    # the revolve sweeps from +X towards -Z by 2*half; rotate it about +Y so it is centred on +Z (wheel top)
    seg = seg.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), -(90 + half_angle))
    return seg.translate(cq.Vector(float(L.A[0]), 0.0, float(L.A[2])))


def tyre_clearance_cutter(P, L: Layout, extra: float = 0.0) -> cq.Shape:
    """Tyre clearance envelope (tyre section radius + ``geometry.tyre_clearance`` + ``extra``)."""
    return _wheel_torus(P, L, P.geometry.tyre_width / 2 + P.geometry.tyre_clearance + extra)


def _unicrown_extras(L: Layout):
    P = L.P
    u, rs = P.unicrown, P.race_seat
    # hollow head with a circular (tyre-clearance) cut in its bottom: the outer shape is a cylinder minus the
    # clearance envelope, the cavity is the same shape inset by head_wall
    head = cyl([0, 0, -u.head_height], Z, u.head_od / 2, u.head_height).cut(tyre_clearance_cutter(P, L))
    if u.head_wall > 0:
        cavity = (cyl([0, 0, -u.head_height - 1], Z, u.head_od / 2 - u.head_wall, u.head_height + 1 - u.head_wall)
                  .cut(tyre_clearance_cutter(P, L, extra=u.head_wall)))
        head = head.cut(cavity)
    ring = cyl([0, 0, -rs.embed], Z, rs.od / 2, rs.height + rs.embed)  # race-seat spigot on top of the head
    return head, ring


def _tab(L: Layout):
    P = L.P
    tb = disc_tab(L)
    face, bp = tb["face"], tb["blade_point"]
    sx = bp[0] - face[0]
    c = np.array([face[0] + sx / 2, L.y_b, face[2]])
    return box(c, [sx, P.disc.tab_thickness_y, P.disc.tab_height]), tb


# ------------------------------------------------------------------------------------------
# weld lines


def _shell(shape):
    return cq.Compound.makeCompound(shape.Faces())


def edge_welds(body, a, b, n=40, tol=0.02):
    """Sample the edges of the fused body that lie on the boundary surfaces of both parts a and b
    (every one of 5 probe points along the edge must be within tol of both shells)."""
    sa, sb = _shell(a), _shell(b)
    pts = []
    for e in body.Edges():
        ok = True
        for u in (0.0, 0.25, 0.5, 0.75, 1.0):
            p = e.positionAt(u)
            probe = cq.Vertex.makeVertex(p.x, p.y, p.z)
            if probe.distance(sa) > tol or probe.distance(sb) > tol:
                ok = False
                break
        if ok:
            pts.append(np.array([[q.x, q.y, q.z] for q in (e.positionAt(u) for u in np.linspace(0, 1, n))]))
    return np.vstack(pts) if pts else np.zeros((0, 3))


def section_welds(a, b, n=40):
    """Intersection curves of the boundary surfaces of solids a and b (BRepAlgoAPI_Section), sampled."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Section

    sec = BRepAlgoAPI_Section(a.wrapped, b.wrapped)
    sec.Build()
    pts = []
    for e in cq.Shape.cast(sec.Shape()).Edges():
        pts.append(np.array([[q.x, q.y, q.z] for q in (e.positionAt(u) for u in np.linspace(0, 1, n))]))
    return np.vstack(pts) if pts else np.zeros((0, 3))


def circle_pts(centre, normal, r, n=72):
    normal = np.asarray(normal, float) / np.linalg.norm(normal)
    e1 = np.cross(normal, [1, 0, 0]) if abs(normal[0]) < 0.9 else np.cross(normal, [0, 1, 0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(normal, e1)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.asarray(centre) + r * (np.outer(np.cos(t), e1) + np.outer(np.sin(t), e2))


def tube_plane_ring(A, d0, R, z_plane, n=72):
    """Where a tilted cylinder (axis through A, direction d0, radius R) meets the plane z = z_plane."""
    e1 = np.cross(d0, [0, 1, 0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d0, e1)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    off = R * (np.outer(np.cos(t), e1) + np.outer(np.sin(t), e2))
    s = (z_plane - A[2] - off[:, 2]) / d0[2]
    return A + off + np.outer(s, d0)


def _inside_cyl(pts, r, z0, z1, tol=0.05):
    rr = np.hypot(pts[:, 0], pts[:, 1])
    return (rr < r - tol) & (pts[:, 2] > z0 + tol) & (pts[:, 2] < z1 - tol)


# ------------------------------------------------------------------------------------------


def build_fork(P, L: Layout | None = None) -> ForkCAD:
    L = L or make_layout(P)
    notes = []
    steer_outer, steer_bore = _steerer(L)
    if L.variant == "unicrown":  # the steerer end is cut to the same tyre clearance envelope as the head
        steer_outer = steer_outer.cut(tyre_clearance_cutter(P, L))
    parts: dict[str, cq.Shape] = {"steerer": steer_outer.cut(steer_bore)}
    welds: dict[str, np.ndarray] = {}
    blades, plugs, outers = {}, {}, {}
    for sign, s in ((+1, "L"), (-1, "R")):
        outers[s], blades[s], plugs[s] = _blade(L, sign)
        parts[f"blade_{s}"] = blades[s]
        parts[f"dropout_{s}"] = plugs[s]
        A, d0, _ = L.side(sign)
        welds[f"blade_{s}_dropout"] = (hood_rim_pts(L, A, d0) if P.dropout.style == "hooded"
                                       else circle_pts(A + L.s_plug * d0, d0, L.R_bo))

    tab, tb = _tab(L)
    parts["tab"] = tab
    pending = [("tab_blade", tab, outers["L"])]

    solids = [steer_outer, *blades.values(), *plugs.values(), tab]
    if L.variant == "crowned":
        crown = _crowned(L)
        parts["crown"] = crown
        solids.append(crown)
        h_c = L.h_c
        welds["steerer_crown"] = circle_pts([0, 0, -h_c], Z, L.r_so)
        for sign, s in ((+1, "L"), (-1, "R")):
            A, d0, _ = L.side(sign)
            welds[f"blade_{s}_crown"] = tube_plane_ring(A, d0, L.R_bo, -h_c)
    else:
        head, ring = _unicrown_extras(L)
        parts["head"], parts["race_ring"] = head, ring
        solids += [head, ring]
        rs = P.race_seat
        welds["ring_steerer"] = circle_pts([0, 0, rs.height], Z, L.r_so)  # steerer exits the race-seat spigot
        for s in ("L", "R"):
            pending.append((f"blade_{s}_head", outers[s], head))  # saddle where each blade arch meets the head

    body = fuse(*solids).cut(steer_bore)
    for name, a, b in pending:
        welds[name] = section_welds(a, b) if name.endswith("_head") else edge_welds(body, a, b)
    # drop weld points buried inside the steerer / ring (not exposed)
    if L.variant == "unicrown" and P.unicrown.head_wall > 0:  # outside saddles only (not the cavity-side seams)
        for s_ in ("L", "R"):
            pts = welds[f"blade_{s_}_head"]
            welds[f"blade_{s_}_head"] = pts[np.hypot(pts[:, 0], pts[:, 1]) >= P.unicrown.head_od / 2 - 0.5]
    for k, pts in list(welds.items()):
        if len(pts) == 0:
            notes.append(f"weld {k}: empty section (dropped)")
            del welds[k]
            continue
        if k not in ("steerer_crown", "ring_steerer"):
            keep = ~_inside_cyl(pts, L.r_so, L.z_sb, L.z_st)
            welds[k] = pts[keep]
            if len(welds[k]) == 0:
                notes.append(f"weld {k}: fully buried (dropped)")
                del welds[k]
    vol = sum(s.Volume() for s in body.Solids())
    return ForkCAD(P, L, body, parts, welds, vol, notes)


def build_tyre(P, L: Layout) -> cq.Shape:
    """Section of the tyre over the crown, for the clearance check only.

    A torus segment (circular section of diameter = tyre width, outer diameter from the drawing) centred above
    the wheel centre. It is NOT part of ``ForkCAD.parts``/``body``, so meshing, FEA and the weld/HAZ bookkeeping
    never see it.
    """
    return _wheel_torus(P, L, P.geometry.tyre_width / 2, P.wheel.tyre_section_half_angle_deg)


def export_step(cad: ForkCAD, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(cq.Workplane(obj=cad.body), str(path))
    return path

