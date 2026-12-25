"""Analytic fork layout shared by the beam model, the CAD builder and the mesher.

No dimension lives here: everything is derived from the parameter set.
Left blade is +Y.  The blade centreline is a straight raked line from the axle upward and, for the
unicrown, a circular bend (radius R, in the plane spanned by the blade direction and -Y) that ends on
the steerer axis where the two blades are mitred on the plane y = 0.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

X, Y, Z = np.eye(3)


def steerer_wall(P, s: float) -> float:
    """Steerer wall thickness at distance s from the lower end of the cut tube."""
    st = P.steerer
    if s <= st.lower_len:
        return st.wall_lower
    if s >= st.lower_len + st.taper_len:
        return st.wall_upper
    f = (s - st.lower_len) / st.taper_len
    return st.wall_lower + f * (st.wall_upper - st.wall_lower)


@dataclass
class Layout:
    P: object
    variant: str
    r_so: float
    R_bo: float
    R_bi: float
    y_b: float  # blade centre-line lateral position at the lower blade
    z_sb: float  # steerer bottom
    z_st: float  # steerer top
    z_lb: float  # lower bearing centre
    z_ub: float
    A: np.ndarray  # left axle centre
    d0: np.ndarray  # unit direction of the straight blade (up, raked back)
    alpha: float
    s_plug: float  # distance A -> top of the dropout plug along d0
    s_end: float  # distance A -> end of straight section along d0 (arc start / crown insert end)
    # unicrown
    R_bend: float = 0.0
    beta: float = 0.0
    theta_bore: float = 0.0  # arc angle where the bore stops
    y_end: float = 0.0
    z_apex: float = 0.0
    delta: float = 0.0  # bore eccentricity at bends (wall thinning)
    # crown
    h_c: float = 0.0
    extra: dict = field(default_factory=dict)

    # ---- blade centreline --------------------------------------------------------------
    def side(self, sign: int):
        """sign=+1 left, -1 right: returns (A, d0, e_in) for that blade."""
        A = self.A * np.array([1, sign, 1])
        e_in = -sign * Y
        return A, self.d0, e_in

    def arc_start(self, sign=1):
        A, d0, _ = self.side(sign)
        return A + self.s_end * d0

    def arc_point(self, theta: float, sign=1):
        A, d0, e_in = self.side(sign)
        Ps = A + self.s_end * d0
        R = self.R_bend
        return Ps + R * np.sin(theta) * d0 + R * (1 - np.cos(theta)) * e_in

    def arc_tangent(self, theta: float, sign=1):
        _, d0, e_in = self.side(sign)
        return np.cos(theta) * d0 + np.sin(theta) * e_in

    def blade_point_straight(self, s: float, sign=1):
        A, d0, _ = self.side(sign)
        return A + s * d0

    def steerer_wall_at_z(self, z: float) -> float:
        return steerer_wall(self.P, z - self.z_sb)


def make_layout(P) -> Layout:
    g, b, st = P.geometry, P.blades, P.steerer
    r_so = st.od / 2
    R_bo = b.od / 2
    R_bi = R_bo - b.wall
    y_tyre = g.tyre_width / 2 + g.tyre_clearance + R_bo
    y_b = max(y_tyre, g.hub_width / 2 + 3.0)
    if b.centre_spacing:
        y_b = b.centre_spacing / 2
    a2c = g.axle_to_crown
    z_ax = -a2c
    s_plug = P.dropout.plug_length

    if P.variant == "crowned":
        h_c = P.crowned.crown_height
        z_mid = -h_c / 2
        alpha = np.arctan2(g.offset, z_mid - z_ax)
        d0 = np.array([-np.sin(alpha), 0.0, np.cos(alpha)])
        A = np.array([g.offset, y_b, z_ax])
        z_top_b = 0.0  # blade tube ends flush with the crown top
        s_end = (z_top_b - z_ax) / np.cos(alpha)
        z_sb = -h_c
        L = Layout(P, "crowned", r_so, R_bo, R_bi, y_b, z_sb, z_sb + st.cut_length, 0, 0, A, d0,
                   alpha, s_plug, s_end, h_c=h_c)
    else:
        R = P.unicrown.bend_radius
        u = P.unicrown
        y_end = u.head_od / 2 - u.head_inset  # blade centreline ends this far from the axis, buried in the head
        cb = 1 - (y_b - y_end) / R
        if not -1 < cb < 1:
            raise ValueError("bend radius too small for the blade spacing")
        beta = np.arccos(cb)
        z_apex = -(R_bo / np.sin(beta) + P.unicrown.blade_top_margin)  # top of the blade end just below z = 0
        alpha = np.arctan2(g.offset, z_apex - z_ax)
        d0 = np.array([-np.sin(alpha), 0.0, np.cos(alpha)])
        A = np.array([g.offset, y_b, z_ax])
        L_tot = (z_apex - z_ax) / np.cos(alpha)
        s_end = L_tot - R * np.sin(beta)
        y_clear = r_so + R_bo + P.unicrown.solid_end_margin
        cbb = 1 - (y_b - y_clear) / R  # bore stops where the blade clears the steerer
        theta_bore = beta if cbb <= np.cos(beta) else np.arccos(min(1.0, cbb))
        z_sb = -u.head_height  # steerer bottom = head bottom
        if -z_sb < 2 * R_bo / np.sin(beta) + 1.0:
            raise ValueError(f"unicrown head_height {u.head_height} too short for the blade ends "
                             f"({2 * R_bo / np.sin(beta) + 1.0:.1f} needed at this bend radius)")
        L = Layout(P, "unicrown", r_so, R_bo, R_bi, y_b, z_sb, z_sb + st.cut_length, 0, 0, A, d0,
                   alpha, s_plug, s_end, R_bend=R, beta=beta, theta_bore=theta_bore,
                   z_apex=z_apex, delta=P.thinning.factor * b.wall, y_end=y_end)
        L.h_c = -z_sb
    L.z_lb = P.bearings.lower_offset
    L.z_ub = L.z_lb + P.bearings.spacing
    if L.z_ub + P.bearings.width / 2 > L.z_st:
        raise ValueError("upper bearing is above the cut steerer top")
    return L


def disc_tab(L: Layout):
    """Flat-mount tab on the left blade: returns dict with face centre, force direction, etc."""
    P = L.P
    phi = np.radians(P.disc.caliper_angle)
    A = L.A
    r = P.disc.mount_radius
    face = A + r * np.array([np.cos(phi), 0.0, np.sin(phi)])
    face[1] = L.y_b
    rhat = np.array([np.cos(phi), 0.0, np.sin(phi)])
    that = np.cross(Y, rhat)  # direction of rotor surface velocity for forward rolling
    # blade axis point at the tab height
    s_t = (face[2] - A[2]) / L.d0[2]
    blade_pt = A + s_t * L.d0
    return dict(face=face, tangent=that / np.linalg.norm(that), blade_point=blade_pt, s_blade=s_t)
