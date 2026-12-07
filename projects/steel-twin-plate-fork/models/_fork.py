"""Geometry for the steel twin-plate-crown fork (helper module; not built on its own).

Frame (mm): steerer axis = +Z, origin on the steerer axis at the crown-race seat plane (top face of the
upper crown plate), +X forward, left blade / disc side = +Y.  The axle sits at
(offset, +-y_axle, -axle_to_crown).  Blades are straight tubes whose axes run from each axle point to the
crown stack mid-plane, so the fork offset comes from the blade angle, not from a bend.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import cadquery as cq
import numpy as np

RHO_CHROMOLY = 7850.0  # kg/m3 (4130 / 25CrMo4)


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _hull(points):
    """Convex hull (monotone chain) of 2D points, counter-clockwise."""
    pts = sorted({(round(float(x), 6), round(float(y), 6)) for x, y in points})
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


@dataclass
class Layout:
    """Derived fork geometry (everything the parts and the report share)."""

    p: dict
    tyre_rc: float = 0.0        # tyre section centre-line radius about the axle
    depth: float = 0.0          # crown stack depth (seat plane to underside of lower plate)
    gap: float = 0.0            # clear distance between the plates
    y_axle: float = 0.0
    y_crown: float = 0.0
    x_crown: float = 0.0
    axle: dict = field(default_factory=dict)   # side (+1/-1) -> np.array
    d: dict = field(default_factory=dict)      # side -> blade axis unit vector (axle -> crown)
    ex: dict = field(default_factory=dict)     # side -> blade local x (fore-aft major axis)
    ey: dict = field(default_factory=dict)
    s_sh: float = 0.0           # axle -> blade lower end along the blade axis (dropout shoulder)
    s_top: float = 0.0          # axle -> blade upper end along the blade axis
    z_top_plate: tuple = (0.0, 0.0)
    z_bot_plate: tuple = (0.0, 0.0)
    fillets: dict = field(default_factory=dict)   # plate -> (blade-side, steerer-side) fillet radius used
    uni: dict = field(default_factory=dict)       # unicrown: side -> bend solution (alpha, l_end, a_T, e, ...)

    @property
    def theta(self):  # fore-aft blade angle from the steerer axis, deg
        d = self.d[1]
        return math.degrees(math.atan2(-d[0], d[2]))

    @property
    def splay(self):  # side view of the lateral lean of each blade, deg
        d = self.d[1]
        return math.degrees(math.atan2(-d[1], d[2]))

    @property
    def blade_cut(self):
        return self.s_top - self.s_sh

    def axis_point(self, side, z):
        """Point of the blade axis at height z."""
        s = (z - self.axle[side][2]) / self.d[side][2]
        return self.axle[side] + s * self.d[side]

    def blade_semi(self, z_local):
        """Outer semi-axes (major, minor) of the blade at distance z_local from the tip."""
        p = self.p
        if is_round_blade(p):
            r = _round_r_out(p, z_local)
            return r, r
        f = min(max(z_local / p["blade_taper_len"], 0.0), 1.0)
        tip = p["blade_tip_od"] / 2
        return tip + (p["blade_major"] / 2 - tip) * f, tip + (p["blade_minor"] / 2 - tip) * f


def is_unicrown(p: dict) -> bool:
    return p["crown_style"] == "unicrown"


def is_round_blade(p: dict) -> bool:
    """Round butted blade (unicrown always; twin-plate with blade_profile = "round") instead of the oval one."""
    return is_unicrown(p) or p.get("blade_profile", "oval") == "round"


def _round_r_out(p: dict, u: float) -> float:
    """Outer radius of the round butted blade at distance u from the tip."""
    r_tip, r_body = p["blade_tip_od"] / 2, p["blade_round_od"] / 2
    ts, tl = p["blade_tip_straight"], p["blade_taper_len"]
    if u <= ts:
        return r_tip
    if u >= ts + tl:
        return r_body
    return r_tip + (r_body - r_tip) * (u - ts) / tl


def _round_wall(p: dict, u: float) -> float:
    """Wall at distance u from the tip: thin, then a transition up to the thick end zone (measured from the stock top)."""
    u1 = p["blade_stock_len"] - p["blade_wall_top_len"] - p["blade_wall_transition"]
    u2 = p["blade_stock_len"] - p["blade_wall_top_len"]
    wk, wt = p["blade_wall_taper"], p["blade_wall_top"]
    if u <= u1:
        return wk
    if u >= u2:
        return wt
    return wk + (wt - wk) * (u - u1) / (u2 - u1)


def _solve_bend(R: float, l0: float, b_q: float):
    """Bend angle alpha and end straight l so that R(1-cos a) + l sin a = b_q (l = l0 unless even 90 deg is not enough)."""
    if b_q >= R + l0:
        return math.pi / 2, b_q - R
    lo, hi = 0.0, math.pi / 2
    for _ in range(80):
        mid = (lo + hi) / 2
        if R * (1 - math.cos(mid)) + l0 * math.sin(mid) < b_q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2, l0


def make_layout(p: dict) -> Layout:
    L = Layout(p=p)
    rc = ((p["tyre_od"] - p["tyre_width"]) / 2 if p.get("tyre_od")
          else p["tyre_bead_dia"] / 2 + p["tyre_width"] / 2)
    L.tyre_rc = rc
    t = p["plate_t"]
    # Deepest crown underside that still clears the tyre by tyre_clearance (checked at the steerer boss front,
    # which is the part of the lower plate over the tyre).
    need = rc + p["tyre_width"] / 2 + p["tyre_clearance"]
    uni = is_unicrown(p)
    x_front = p["uni_cone_od_bottom"] / 2 if uni else p["steerer_boss_r"]
    d_max = p["axle_to_crown"] - math.sqrt(need**2 - (p["offset"] - x_front) ** 2)
    if uni:
        # one short conical head, just tall enough to take the bent blade ends
        gap = 0.0
        L.depth = p["uni_head_h"] if p["uni_head_h"] else min(math.floor(d_max * 2) / 2, p["uni_head_h_max"])
    elif p["steerer_style"] == "tapered":
        # the Ø39.8 section below the race ring runs through both plates: the ring seats on the top plate
        gap = p["tp_lower_len"] - 2 * t
    else:
        gap = p["plate_gap"] if p["plate_gap"] is not None else math.floor((d_max - 2 * t) * 2) / 2
    L.gap = gap
    if not uni:
        L.depth = 2 * t + gap
    L.z_top_plate = (-t, 0.0)
    L.z_bot_plate = (-L.depth, -L.depth + t)
    L.y_axle = p["hub_width"] / 2 + 5.0
    y_tyre = p["tyre_width"] / 2 + p["tyre_clearance"] + (p["blade_round_od"] if uni else p["blade_minor"]) / 2
    if uni:
        y_tyre += p["uni_y_extra"]      # the bent blade sweeps closer to the tyre than its crown-point section
    # keep a web of >= 6 mm between the steerer boss and the blade bosses so the plate outline stays one piece
    y_boss = p["steerer_boss_r"] + p["blade_minor"] / 2 + p["hole_gap"] + p["blade_rim"] + 6.0
    L.y_crown = p["crown_half_spacing"] if p["crown_half_spacing"] is not None else max(y_tyre, y_boss)
    L.x_crown = p["blade_x_at_crown"]
    for s in (1, -1):
        a = np.array([p["offset"], s * L.y_axle, -p["axle_to_crown"]])
        c = np.array([L.x_crown, s * L.y_crown, -L.depth / 2])
        L.axle[s] = a
        d = _unit(c - a)
        L.d[s] = d
        ex = _unit(np.array([1.0, 0, 0]) - d[0] * d)
        L.ex[s] = ex
        L.ey[s] = np.cross(d, ex)
    L.s_sh = p["dropout_neck"]
    if uni:
        rs = steerer_seat_od(p) / 2
        zq = -L.depth / 2
        for _ in range(6):
            q = np.array([0.0, 0.0, zq])
            for s in (1, -1):
                v = q - L.axle[s]
                a_q = float(v @ L.d[s])
                ev = v - a_q * L.d[s]
                b_q = float(np.linalg.norm(ev))
                alpha, l_end = _solve_bend(p["uni_bend_r"], p["uni_end_straight"], b_q)
                a_t = a_q - p["uni_bend_r"] * math.sin(alpha) - l_end * math.cos(alpha)
                L.uni[s] = dict(e=ev / b_q, alpha=alpha, l_end=l_end, a_t=a_t, a_q=a_q, b_q=b_q)
            # the blade centreline climbs toward the axis at (90 deg - alpha) above horizontal: aim it so it is
            # mid-height of the head where it meets the steerer surface, not where it would reach the axis
            zq = -L.depth / 2 + rs * math.tan(math.pi / 2 - L.uni[1]["alpha"])
        return L
    s_plate_top = -L.axle[1][2] / L.d[1][2]
    L.s_top = s_plate_top + p["blade_top_protrusion"]
    return L


# --------------------------------------------------------------------------------------------------
# Tubes
# --------------------------------------------------------------------------------------------------

def steerer_seat_od(p: dict) -> float:
    """OD of the steerer where it passes through the crown plates."""
    return p["tp_lower_od"] if p["steerer_style"] == "tapered" else p["steerer_od"]


def steerer(p: dict, L: Layout) -> cq.Workplane:
    z0 = -L.depth  # lower end flush with the underside of the lower plate
    if p["steerer_style"] == "tapered":
        return _tapered_steerer(p, z0)
    ro = p["steerer_od"] / 2
    w1, w2 = p["steerer_wall_thick"], p["steerer_wall_thin"]
    a, b = p["steerer_thick_len"], p["steerer_thick_len"] + p["steerer_taper_len"]
    n = p["steerer_length"]
    pts = [(ro, z0), (ro, z0 + n), (ro - w2, z0 + n), (ro - w2, z0 + b), (ro - w1, z0 + a), (ro - w1, z0)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def _tapered_steerer(p: dict, z0: float) -> cq.Workplane:
    """1-1/8 top, 39.8 bottom (drawing TBE-STR-28.6-1.5-39.8-2.4-450) with the welded race ring.

    From the lower end: lower_len of the large OD, the race ring (3 + 2 chamfer), a short straight to 7 mm,
    the taper, then the 28.6 tube up to the total length.
    """
    ro_t, ri_t = p["tp_top_od"] / 2, p["tp_top_id"] / 2
    ro_b = p["tp_lower_od"] / 2
    ri_b = ro_b - p["tp_lower_wall"]
    z_ring = z0 + p["tp_lower_len"]
    z_t0 = z_ring + p["tp_ring_straight"]        # taper starts
    z_t1 = z_t0 + p["tp_taper_len"]
    z_top = z0 + p["tp_total_len"]
    pts = [(ro_b, z0), (ro_b, z_t0), (ro_t, z_t1), (ro_t, z_top), (ri_t, z_top), (ri_t, z_t1),
           (ri_b, z_t0), (ri_b, z0)]
    tube = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    ro_r, t_r = p["tp_ring_od"] / 2, p["tp_ring_t"]
    ring_pts = [(ro_b, z_ring), (ro_r, z_ring), (ro_r, z_ring + 3.0), (p["tp_ring_chamfer_od"] / 2, z_ring + t_r),
                (ro_b, z_ring + t_r)]
    ring = cq.Workplane("XZ").polyline(ring_pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return tube.union(ring)


def blade_local(p: dict, cut_len: float) -> cq.Workplane:
    """Butted/tapered blade, local frame: axis +Z, z = 0 at the dropout-end tip, major axis along X."""
    ta = p["blade_taper_len"]
    ro_tip = p["blade_tip_od"] / 2
    a, b = p["blade_major"] / 2, p["blade_minor"] / 2
    straight = cut_len - ta
    outer = (cq.Workplane("XY").circle(ro_tip).workplane(offset=ta).ellipse(a, b).loft(ruled=True)
             .union(cq.Workplane("XY").workplane(offset=ta).ellipse(a, b).extrude(straight)))
    # Bore: tip bore sized to the dropout plug; wall 1.2 -> 0.9 across the transition, 0.9 along the taper.
    wt, wk = p["blade_wall_top"], p["blade_wall_taper"]
    tr = p["blade_wall_transition"]
    z1 = ta - tr
    f = z1 / ta
    a1 = ro_tip + (a - ro_tip) * f - wk
    b1 = ro_tip + (b - ro_tip) * f - wk
    r_tip_in = p["plug_dia"] / 2 + p["braze_gap"]
    inner = (cq.Workplane("XY").circle(r_tip_in).workplane(offset=z1).ellipse(a1, b1)
             .workplane(offset=tr).ellipse(a - wt, b - wt).loft(ruled=True)
             .union(cq.Workplane("XY").workplane(offset=ta).ellipse(a - wt, b - wt).extrude(straight + 1)))
    return outer.cut(inner)


def _round_straight(p: dict, u_t: float) -> cq.Workplane:
    """Straight butted part of the round blade, local frame: axis +Z, z = 0 at the tip, up to z = u_t."""
    r_tip = p["blade_tip_od"] / 2
    ts, tl = p["blade_tip_straight"], p["blade_taper_len"]
    u1 = p["blade_stock_len"] - p["blade_wall_top_len"] - p["blade_wall_transition"]
    u2 = p["blade_stock_len"] - p["blade_wall_top_len"]
    bps = sorted({u for u in (0.0, ts, ts + tl, u1, u2, u_t) if 0.0 <= u <= u_t})
    outer = [(_round_r_out(p, u), u) for u in bps]
    inner = [(_round_r_out(p, u) - _round_wall(p, u), u) for u in bps]
    if p["blade_tip_bore"] and ts > 0:   # thick-walled tip insert zone bored to the plug
        rb = p["blade_tip_bore"] / 2
        inner = [(rb, 0.0), (rb, ts)] + [pt for pt, u in zip(inner, bps) if u >= ts]
    del r_tip
    pts = outer + inner[::-1]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def _bend_path(p: dict, L: Layout, side: int):
    info = L.uni[side]
    d, e, A = L.d[side], info["e"], L.axle[side]
    R, al = p["uni_bend_r"], info["alpha"]
    T = A + info["a_t"] * d
    pm = T + R * (math.sin(al / 2) * d + (1 - math.cos(al / 2)) * e)
    pe = T + R * (math.sin(al) * d + (1 - math.cos(al)) * e)
    q = pe + info["l_end"] * (math.cos(al) * d + math.sin(al) * e)
    v = lambda a: cq.Vector(*[float(x) for x in a])  # noqa: E731
    path = cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(v(T), v(pm), v(pe)), cq.Edge.makeLine(v(pe), v(q))])
    return path, v(T), v(d)


def _bend_solid(p: dict, L: Layout, side: int, hollow: bool) -> cq.Shape:
    path, T, d = _bend_path(p, L, side)
    u_t = L.uni[side]["a_t"] - L.s_sh
    ro = p["blade_round_od"] / 2
    outer = cq.Wire.makeCircle(ro, T, d)
    inner = [cq.Wire.makeCircle(ro - _round_wall(p, u_t), T, d)] if hollow else []
    return cq.Solid.sweep(outer, inner, path, True, False, None, "right")


def _round_blade(p: dict, L: Layout, side: int) -> cq.Shape:
    info = L.uni[side]
    u_t = info["a_t"] - L.s_sh
    plane = cq.Plane(origin=tuple(L.axle[side] + L.s_sh * L.d[side]), xDir=tuple(L.ex[side]), normal=tuple(L.d[side]))
    straight = _round_straight(p, u_t).val().moved(cq.Location(plane))
    bent = _bend_solid(p, L, side, hollow=True)
    rs = steerer_seat_od(p) / 2   # cope the end on the steerer
    cyl = cq.Solid.makeCylinder(rs, 4 * L.depth, cq.Vector(0, 0, -2 * L.depth), cq.Vector(0, 0, 1))
    bent = bent.cut(cyl)
    return cq.Workplane().add(straight).union(cq.Workplane().add(bent)).val()


def round_blade_length(p: dict, L: Layout, side: int = 1) -> float:
    """Unbent stock length used: tip to the coped end (measured on the centreline, end at the steerer axis)."""
    info = L.uni[side]
    return (info["a_t"] - L.s_sh) + p["uni_bend_r"] * info["alpha"] + info["l_end"]


def cone(p: dict, L: Layout) -> cq.Shape:
    """Conical head: a shell round the steerer, capped by a flange on top, that the bent blade ends pass into."""
    rs = steerer_seat_od(p) / 2 + p["hole_gap"]
    rt, rb = p["uni_cone_od_top"] / 2, p["uni_cone_od_bottom"] / 2
    w, cap, h = p["uni_wall"], p["uni_cap_t"], L.depth
    pts = [(rs, 0.0), (rt, 0.0), (rb, -h), (rb - w, -h), (rt - w, -cap), (rs, -cap)]
    shell = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    for s in (1, -1):    # the blades pass through the wall: cut with their full (unbored) envelope
        shell = shell.cut(_bend_solid(p, L, s, hollow=False))
    return shell


def blade(p: dict, L: Layout, side: int) -> cq.Shape:
    if is_unicrown(p):
        return _round_blade(p, L, side)
    if is_round_blade(p):
        solid = _round_straight(p, L.blade_cut).val()
    else:
        solid = blade_local(p, L.blade_cut).val()
    plane = cq.Plane(origin=tuple(L.axle[side] + L.s_sh * L.d[side]), xDir=tuple(L.ex[side]),
                     normal=tuple(L.d[side]))
    return solid.moved(cq.Location(plane))


# --------------------------------------------------------------------------------------------------
# Dropouts (cast, plug style, thru-axle)
# --------------------------------------------------------------------------------------------------

def dropout(p: dict, L: Layout, side: int) -> cq.Shape:
    thick = p["dropout_thick_left"] if side == 1 else p["dropout_thick_right"]
    hole_d = p["axle_hole_left"] if side == 1 else p["axle_hole_right"]
    re_ = p["dropout_eye_od"] / 2
    rt = p["blade_tip_od"] / 2          # web narrows to the blade tip OD at the shoulder
    s = L.s_sh - 0.3   # small relief: the blade end is square to the true axis, the web to its side-view projection
    al = math.asin((re_ - rt) / s)
    ca, sa = math.cos(al), math.sin(al)
    poly = [(re_ * ca, re_ * sa), (rt, s), (-rt, s), (-re_ * ca, re_ * sa)]
    y_in = p["hub_width"] / 2                    # inner face of the dropout at the hub
    y_hi, y_lo = (y_in + thick, y_in) if side == 1 else (-y_in, -y_in - thick)
    # web centred halfway between the blade axis at the axle and at the shoulder (the blades splay a little)
    yc = 0.5 * (L.axle[side][1] + (L.axle[side] + L.s_sh * L.d[side])[1])
    wt = p["dropout_web_t"]

    def prism(wp_fn, ya, yb):
        hi, lo = max(ya, yb), min(ya, yb)
        return wp_fn(cq.Workplane("XZ", origin=(0, hi, 0))).extrude(hi - lo)

    # thick eye boss (full 10 / 14 mm) + thinner web narrowing to the blade tip OD + round neck into the plug
    boss = prism(lambda w: w.circle(re_), y_lo, y_hi)
    web = prism(lambda w: w.polyline(poly).close(), yc - wt / 2, yc + wt / 2)
    body = boss.union(web)
    body = body.cut(prism(lambda w: w.circle(hole_d / 2), y_lo - 1, y_hi + 1))
    psi = math.degrees(math.atan2(L.d[side][0], L.d[side][2]))
    # y is already set by the faces above, so only x/z are translated
    web = body.val().rotate((0, 0, 0), (0, 1, 0), psi).translate((float(L.axle[side][0]), 0.0, float(L.axle[side][2])))
    pnt = L.axle[side] + (L.s_sh - 1.0) * L.d[side]
    plug = cq.Solid.makeCylinder(p["plug_dia"] / 2, p["plug_len"] + 1.0, cq.Vector(*pnt), cq.Vector(*L.d[side]))
    neck_p = L.axle[side] + (L.s_sh - 8.0) * L.d[side]       # round collar into the plug, on the true blade axis
    neck = cq.Solid.makeCylinder(rt, 7.95, cq.Vector(*neck_p), cq.Vector(*L.d[side]))
    return cq.Workplane().add(web).union(cq.Workplane().add(plug)).union(cq.Workplane().add(neck)).val()


# --------------------------------------------------------------------------------------------------
# Crown plates
# --------------------------------------------------------------------------------------------------

def _section_pts(p, L, side, z0, grow, n=72):
    """Boundary of (blade oval grown by `grow`) cut by the horizontal plane z = z0, as 3D points."""
    a = p["blade_major"] / 2 + grow
    b = p["blade_minor"] / 2 + grow
    d, ex, ey, A = L.d[side], L.ex[side], L.ey[side], L.axle[side]
    pts = []
    for k in range(n):
        tau = 2 * math.pi * k / n
        off = a * math.cos(tau) * ex + b * math.sin(tau) * ey
        s = (z0 - A[2] - off[2]) / d[2]
        q = A + s * d + off
        pts.append((float(q[0]), float(q[1]), float(z0)))
    return pts


def _slanted_pts(p, L, side, s0, grow, n=72):
    a = p["blade_major"] / 2 + grow
    b = p["blade_minor"] / 2 + grow
    d, ex, ey, A = L.d[side], L.ex[side], L.ey[side], L.axle[side]
    pts = []
    for k in range(n):
        tau = 2 * math.pi * k / n
        q = A + s0 * d + a * math.cos(tau) * ex + b * math.sin(tau) * ey
        pts.append(tuple(float(v) for v in q))
    return pts


def _loft(pts_a, pts_b):
    wa = cq.Wire.makePolygon([cq.Vector(*q) for q in pts_a], close=True)
    wb = cq.Wire.makePolygon([cq.Vector(*q) for q in pts_b], close=True)
    return cq.Solid.makeLoft([wa, wb], True)


def plate(p: dict, L: Layout, which: str) -> cq.Shape:
    t = p["plate_t"]
    z_lo, z_hi = L.z_top_plate if which == "top" else L.z_bot_plate
    z_mid = (z_lo + z_hi) / 2
    gap = p["hole_gap"]
    rim = p["blade_rim"]
    cen = {s: L.axis_point(s, z_mid) for s in (1, -1)}
    ra = steerer_seat_od(p) / 2 + gap

    # Outline: steerer boss + blade bosses joined by narrow webs, concave corners radiused.
    aa = (p["blade_major"] / 2 + gap) / math.cos(math.radians(L.theta)) + t * math.tan(math.radians(abs(L.theta))) / 2
    bb = p["blade_minor"] / 2 + gap
    body = cq.Workplane("XY").circle(p["steerer_boss_r"]).extrude(t)
    for s in (1, -1):
        cx, cy = float(cen[s][0]), float(cen[s][1])
        body = body.union(cq.Workplane("XY").center(cx, cy).ellipse(aa + rim, bb + rim).extrude(t))
        dist = math.hypot(cx, cy)
        ang = math.degrees(math.atan2(cy, cx))
        w = p["web_w"]
        body = body.union(cq.Workplane("XY").center(cx / 2, cy / 2).slot2D(dist + w, w, ang).extrude(t))
    # Every concave corner, blade side then steerer side, same radius. The web/ellipse intersections are splines,
    # which a "|Z" selector skips, so pick vertical edges by their extent. Two passes: one call with all of them fails.
    def vertical(b, near_blade):
        return [e for e in b.edges().vals()
                if e.BoundingBox().zlen > 0.9 * t and e.BoundingBox().xlen < 0.05 and e.BoundingBox().ylen < 0.05
                and (math.hypot(e.Center().x, e.Center().y) > p["steerer_boss_r"] + 2.0) == near_blade]

    # The straight part of a web between its two corners can be short (large steerer boss, close blades), so the
    # requested radii are shrunk until both fit.
    base, k = body, 0
    while True:
        rb, rs = p["corner_r_blade"] * 0.85**k, p["corner_r"] * 0.85**k
        try:
            body = base.newObject(vertical(base, True)).fillet(rb)
            body = body.newObject(vertical(body, False)).fillet(rs)
            break
        except Exception:
            k += 1
            if rs < 2.0:
                raise
    L.fillets[which] = (round(rb, 1), round(rs, 1))
    body = body.cut(cq.Workplane("XY").workplane(offset=-1).circle(ra).extrude(t + 2))
    body = body.translate((0, 0, z_lo))

    # Blade holes: laser-cut square to the plate (section of the tube by the plate faces, lofted) or on a bevel.
    hole_solids = []
    for s in (1, -1):
        if p["hole_cut"] == "vertical":
            top = _section_pts(p, L, s, z_hi + 0.5, gap)
            bot = _section_pts(p, L, s, z_lo - 0.5, gap)
            hole_solids.append(_loft(top, bot))
        else:
            s_c = (z_mid - L.axle[s][2]) / L.d[s][2]
            hl = (t / 2 + 2) / abs(L.d[s][2])
            hole_solids.append(_loft(_slanted_pts(p, L, s, s_c + hl, gap), _slanted_pts(p, L, s, s_c - hl, gap)))
    out = body.val()
    for h in hole_solids:
        out = out.cut(h)
    return out


# --------------------------------------------------------------------------------------------------
# Crown drum (optional) and headset context geometry
# --------------------------------------------------------------------------------------------------

def drum(p: dict, L: Layout) -> cq.Shape:
    """Conical thin-wall drum between the plates, around the steerer, butting both plate faces.

    Wide end (drum_od) at the top plate to flow into the headset cup, narrow end (drum_od_bottom) at the lower plate.
    Equal diameters give a plain cylinder.
    """
    w = p["drum_wall"]
    ro_t = p["drum_od"] / 2
    ro_b = (p["drum_od_bottom"] or p["drum_od"]) / 2
    z_lo, z_hi = L.z_bot_plate[1], L.z_top_plate[0]
    pts = [(ro_b - w, z_lo), (ro_b, z_lo), (ro_t, z_hi), (ro_t - w, z_hi)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()


def headset(p: dict):
    """Lower headset cup and the bottom of the head tube, for visual context only. Returns (cup, head_tube).

    The cup sits `race_stack` above whatever the crown offers: the plate top, or the top of the race ring on the
    tapered steerer.
    """
    tap = p["steerer_style"] == "tapered"
    z0 = (p["tp_ring_t"] if tap else 0.0) + p["race_stack"]
    ro, rb = (p["tp_cup_od"], p["tp_cup_bore"]) if tap else (p["cup_od"], p["cup_bore"])
    ro, rb = ro / 2, rb / 2
    rt = (p["tp_ht_od"] if tap else p["ht_od"]) / 2
    z1 = z0 + p["cup_h"]
    cup = (cq.Workplane("XZ").polyline([(rb, z0), (ro, z0), (ro, z0 + 4.0), (rt, z1), (rb, z1)]).close()
           .revolve(360, (0, 0, 0), (0, 1, 0)).val())
    ht_len = p["tp_ht_len"] if tap else p["ht_len"]
    ht = (cq.Workplane("XZ").polyline([(rt - p["ht_wall"], z1), (rt, z1), (rt, z1 + ht_len),
                                       (rt - p["ht_wall"], z1 + ht_len)]).close()
          .revolve(360, (0, 0, 0), (0, 1, 0)).val())
    return cup, ht


# --------------------------------------------------------------------------------------------------
# Flat-mount tab (left blade)
# --------------------------------------------------------------------------------------------------

def disc_tab(p: dict, L: Layout):
    """Flat mount: two small bosses on the rear of the left blade, bolt axes pointing back, 34 mm apart along the leg.

    Each boss is a short cylinder (face distance `fm_face` behind the blade axis) with a thin gusset to the blade's
    rear-inner surface (the rotor plane is inboard of the blade, so the boss sits a little inboard of the leg).
    """
    side = 1
    d = L.d[side]
    g = _unit(np.array([d[0], 0.0, d[2]]))               # leg direction in the side view
    nrear = np.array([-g[2], 0.0, g[0]])                  # perpendicular, pointing rearward
    A = L.axle[side]
    R, hb, gt = p["fm_boss_r"], p["fm_boss_h"], p["fm_gusset_t"]
    y_r = p["rotor_y"]
    tab = None
    for wv in (p["fm_bolt1"], p["fm_bolt1"] + p["fm_spacing"]):
        O = A + wv * g
        s_ax = (O[2] - A[2]) / d[2]
        y_ax = float(A[1] + s_ax * d[1])
        a_, b_ = L.blade_semi(s_ax - L.s_sh)
        face_c = O + p["fm_face"] * nrear
        boss_c = cq.Vector(float(face_c[0]), y_r, float(face_c[2]))
        back = cq.Vector(*(-nrear))
        boss = cq.Workplane().add(cq.Solid.makeCylinder(R, hb, boss_c, back))
        plane = cq.Plane(origin=(float(O[0]), 0.0, float(O[2])), xDir=tuple(nrear), normal=tuple(g))
        pts = [(p["fm_face"] - hb, -(y_r + R)), (p["fm_face"], -(y_r + R)),
               (p["fm_face"], -(y_r - R)), (p["fm_face"] - hb, -(y_r - R))]
        for tdeg in (-15.0, -60.0):                       # on the blade's rear-inner surface (just inside the wall)
            t = math.radians(tdeg)
            pts.append((0.96 * a_ * math.cos(t), -(y_ax + 0.96 * b_ * math.sin(t))))
        gus = cq.Workplane(plane).polyline(_hull(pts)).close().extrude(gt / 2, both=True)
        one = boss.union(gus)
        one = one.cut(cq.Workplane().add(cq.Solid.makeCylinder(p["fm_drill"] / 2, p["fm_hole_depth"], boss_c, back)))
        tab = one if tab is None else tab.union(one)
    return tab.val(), {}


# --------------------------------------------------------------------------------------------------
# Tyre
# --------------------------------------------------------------------------------------------------

def tyre_full(p: dict, L: Layout) -> cq.Shape:
    return cq.Solid.makeTorus(L.tyre_rc, p["tyre_width"] / 2, cq.Vector(p["offset"], 0, -p["axle_to_crown"]),
                              cq.Vector(0, 1, 0))


def tyre_sector(p: dict, L: Layout, half_deg: float = 28.0) -> cq.Shape:
    """Display-only arc of the tyre centred over the crown."""
    zc = -p["axle_to_crown"]
    ring = (cq.Workplane("YZ", origin=(p["offset"], 0, 0)).center(0, zc + L.tyre_rc)
            .circle(p["tyre_width"] / 2)
            .revolve(2 * half_deg, (0, -L.tyre_rc, 0), (1, -L.tyre_rc, 0)))
    return ring.val().rotate((p["offset"], 0, zc), (p["offset"], 1, zc), -half_deg)


def build_all(p: dict):
    """Return (layout, parts dict name -> shape, extras)."""
    L = make_layout(p)
    parts = {"steerer": steerer(p, L).val()}
    if is_unicrown(p):
        parts["crown_cone"] = cone(p, L)
    else:
        parts["plate_top"] = plate(p, L, "top")
        parts["plate_bottom"] = plate(p, L, "bottom")
    parts["blade_0"] = blade(p, L, 1)
    parts["blade_1"] = blade(p, L, -1)
    parts["dropout_left"] = dropout(p, L, 1)
    parts["dropout_right"] = dropout(p, L, -1)
    if p["drum_od"] and not is_unicrown(p):
        parts["crown_drum"] = drum(p, L)
    tab, tinfo = disc_tab(p, L)
    parts["flat_mount_tab"] = tab
    return L, parts, tinfo
