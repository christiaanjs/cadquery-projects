"""Milestone 1: 3D Euler-Bernoulli frame solver (plain numpy) and the fork beam model.

Units: mm, N, MPa.  Dofs per node: ux uy uz rx ry rz.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .geometry import Layout, disc_tab, make_layout, steerer_wall

# ----------------------------------------------------------------------------------------
# sections


@dataclass
class Section:
    A: float
    Iy: float  # bending in local x-z plane (about local y)
    Iz: float  # bending in local x-y plane (about local z)
    J: float
    cy: float  # max fibre distance along local y
    cz: float
    tau_k: float  # torsional shear = T * tau_k (1/mm^3)
    name: str = ""


def tube(od: float, wall: float, name="tube") -> Section:
    ro, ri = od / 2, od / 2 - wall
    A = np.pi * (ro**2 - ri**2)
    I = np.pi / 4 * (ro**4 - ri**4)
    return Section(A, I, I, 2 * I, ro, ro, ro / (2 * I), name)


def rod(od: float, name="rod") -> Section:
    return tube(od, od / 2, name)


def box_tube(b: float, h: float, w: float, name="box") -> Section:
    """Closed rectangular tube, b = extent along local y, h = extent along local z, wall w."""
    bi, hi = b - 2 * w, h - 2 * w
    A = b * h - bi * hi
    Iz = (h * b**3 - hi * bi**3) / 12  # bending in x-y plane (about z): width b
    Iy = (b * h**3 - bi * hi**3) / 12
    Am = (b - w) * (h - w)
    J = 4 * Am**2 * w / (2 * ((b - w) + (h - w)))
    return Section(A, Iy, Iz, J, b / 2, h / 2, 1 / (2 * Am * w), name)


def rect(bx: float, hz: float, name="rect") -> Section:
    """Solid rectangle, bx along local y, hz along local z."""
    a, c = max(bx, hz), min(bx, hz)
    J = a * c**3 * (1 / 3 - 0.21 * (c / a) * (1 - c**4 / (12 * a**4)))
    return Section(bx * hz, bx * hz**3 / 12, hz * bx**3 / 12, J, bx / 2, hz / 2, c / 2 / J, name)


def rigidify(s: Section, k=1e4, name=None) -> Section:
    return Section(s.A * k, s.Iy * k, s.Iz * k, s.J * k, s.cy, s.cz, s.tau_k / k, name or s.name)


# ----------------------------------------------------------------------------------------
# frame solver


def local_stiffness(E, G, L, s: Section):
    k = np.zeros((12, 12))
    EA = E * s.A / L
    GJ = G * s.J / L
    k[0, 0] = k[6, 6] = EA
    k[0, 6] = k[6, 0] = -EA
    k[3, 3] = k[9, 9] = GJ
    k[3, 9] = k[9, 3] = -GJ
    # bending in x-y plane (v, rz) uses Iz
    a = E * s.Iz
    for (v1, r1, v2, r2), sg in (((1, 5, 7, 11), 1.0), ((2, 4, 8, 10), -1.0)):
        if sg == -1.0:
            a = E * s.Iy
        kk = a / L**3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L**2, -6 * L, 2 * L**2],
                                  [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L**2, -6 * L, 4 * L**2]])
        if sg == -1.0:  # x-z plane: rotation sign flips
            T = np.diag([1, -1, 1, -1])
            kk = T @ kk @ T
        idx = [v1, r1, v2, r2]
        for i in range(4):
            for j in range(4):
                k[idx[i], idx[j]] += kk[i, j]
    return k


def rotation(p1, p2, ref=(0, 0, 1)):
    ex = p2 - p1
    L = np.linalg.norm(ex)
    ex = ex / L
    ref = np.asarray(ref, float)
    if abs(ex @ ref) > 0.99:
        ref = np.array([1.0, 0, 0]) if abs(ex[0]) < 0.9 else np.array([0, 1.0, 0])
    ez = np.cross(ex, ref)
    ez /= np.linalg.norm(ez)
    ey = np.cross(ez, ex)
    R = np.vstack([ex, ey, ez])
    T = np.zeros((12, 12))
    for i in range(4):
        T[3 * i:3 * i + 3, 3 * i:3 * i + 3] = R
    return L, T


@dataclass
class Elem:
    n1: int
    n2: int
    sec: Section
    group: str
    ref: tuple = (0, 0, 1)
    E: float | None = None


class Frame:
    def __init__(self, E: float, nu: float, rho: float):
        self.E, self.G, self.rho = E, E / (2 * (1 + nu)), rho
        self.nodes: list[np.ndarray] = []
        self.elems: list[Elem] = []
        self.fixed: dict[tuple[int, int], float] = {}
        self.loads: dict[tuple[int, int], float] = {}
        self.names: dict[str, int] = {}

    def node(self, p, name=None) -> int:
        p = np.asarray(p, float)
        for i, q in enumerate(self.nodes):
            if np.linalg.norm(p - q) < 1e-6:
                if name:
                    self.names[name] = i
                return i
        self.nodes.append(p)
        i = len(self.nodes) - 1
        if name:
            self.names[name] = i
        return i

    def add(self, p1, p2, sec: Section, group: str, ref=(0, 0, 1), n=None) -> list[int]:
        """Add a (possibly subdivided) element between points; returns node ids."""
        p1, p2 = np.asarray(p1, float), np.asarray(p2, float)
        n = n or 1
        ids = [self.node(p1 + (p2 - p1) * i / n) for i in range(n + 1)]
        for a, b in zip(ids[:-1], ids[1:]):
            self.elems.append(Elem(a, b, sec, group, ref))
        return ids

    def fix(self, node, dofs):
        for d in dofs:
            self.fixed[(node, d)] = 0.0

    def load(self, node, f6):
        for d, v in enumerate(f6):
            if v:
                self.loads[(node, d)] = self.loads.get((node, d), 0.0) + v

    def solve(self):
        nn = len(self.nodes)
        K = np.zeros((6 * nn, 6 * nn))
        cache = []
        for e in self.elems:
            p1, p2 = self.nodes[e.n1], self.nodes[e.n2]
            L, T = rotation(p1, p2, e.ref)
            kl = local_stiffness(e.E or self.E, self.G, L, e.sec)
            kg = T.T @ kl @ T
            idx = list(range(6 * e.n1, 6 * e.n1 + 6)) + list(range(6 * e.n2, 6 * e.n2 + 6))
            K[np.ix_(idx, idx)] += kg
            cache.append((L, T, kl, idx))
        F = np.zeros(6 * nn)
        for (n, d), v in self.loads.items():
            F[6 * n + d] += v
        fixed = np.array(sorted(6 * n + d for (n, d) in self.fixed))
        free = np.setdiff1d(np.arange(6 * nn), fixed)
        u = np.zeros(6 * nn)
        u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
        react = K @ u - F
        self.u, self.K, self.cache, self.react = u, K, cache, react
        return u

    def disp(self, node):
        return self.u[6 * node:6 * node + 3]

    def element_stress(self, ie: int):
        """von Mises (beam theory, outer fibre, both ends) -> (vm_end1, vm_end2, bending_end1, bending_end2)."""
        e = self.elems[ie]
        L, T, kl, idx = self.cache[ie]
        f = kl @ (T @ self.u[idx])
        s = e.sec
        out = []
        for off in (0, 6):
            N, My, Mz, Tq = f[off + 0], f[off + 4], f[off + 5], f[off + 3]
            sig_b = abs(Mz) * s.cy / s.Iz + abs(My) * s.cz / s.Iy
            sig = abs(N) / s.A + sig_b
            tau = abs(Tq) * s.tau_k
            out.append((np.sqrt(sig**2 + 3 * tau**2), sig_b))
        return out[0][0], out[1][0], out[0][1], out[1][1]

    def mass(self, groups=None):
        m = 0.0
        for e in self.elems:
            if groups and e.group not in groups:
                continue
            L = np.linalg.norm(self.nodes[e.n2] - self.nodes[e.n1])
            m += e.sec.A * L * self.rho
        return m * 1e-9  # mm^3 * kg/m^3 -> kg  (1 mm^3 = 1e-9 m^3). Rigidified sections are inflated.


# ----------------------------------------------------------------------------------------
# fork model


@dataclass
class ForkBeam:
    frame: Frame
    L: Layout
    axle: dict
    tab_node: int | None = None
    info: dict = field(default_factory=dict)


def _steerer_stations(L: Layout, extra_z):
    """z stations along the steerer: all breakpoints, subdivided to <= 10 mm."""
    st = L.P.steerer
    zs = {L.z_sb, L.z_st, L.z_lb, L.z_ub, 0.0, L.z_sb + st.lower_len,
          L.z_sb + st.lower_len + st.taper_len, *extra_z}
    zs = sorted(z for z in zs if L.z_sb - 1e-9 <= z <= L.z_st + 1e-9)
    out = [zs[0]]
    for a, b in zip(zs[:-1], zs[1:]):
        n = max(1, int(np.ceil((b - a) / 10.0)))
        out += [a + (b - a) * i / n for i in range(1, n + 1)]
    return out


def build_fork_beam(P, mat, L: Layout | None = None, with_tab=True) -> ForkBeam:
    L = L or make_layout(P)
    fr = Frame(mat.E, mat.nu, mat.density)
    st, bl = P.steerer, P.blades
    r_so, R_bo = L.r_so, L.R_bo
    axle = {}
    ids_blade = {}

    # ---- steerer -------------------------------------------------------------------------
    extra = []
    if L.variant == "crowned":
        extra.append(-L.h_c / 2)
    else:
        extra.append(L.z_apex)
    zs = _steerer_stations(L, extra)
    bw = P.crowned.boss_wall if L.variant == "crowned" else 0.0
    steer_nodes = []
    for a, b in zip(zs[:-1], zs[1:]):
        zm = 0.5 * (a + b)
        wall = steerer_wall(P, zm - L.z_sb)
        if L.variant == "crowned" and zm < 0:
            sec = tube(2 * (r_so + bw), bw + wall, "steerer+boss")
            grp = "crown"
        else:
            sec = tube(st.od, wall, "steerer")
            grp = "crown" if (L.variant == "unicrown" and zm < L.z_apex + 20) else "steerer"
        fr.add([0, 0, a], [0, 0, b], sec, grp)
    for z in zs:
        steer_nodes.append(fr.node([0, 0, z]))
    n_lb = fr.node([0, 0, L.z_lb], "bearing_lower")
    n_ub = fr.node([0, 0, L.z_ub], "bearing_upper")
    fr.fix(n_lb, (0, 1, 2))
    fr.fix(n_ub, (0, 1, 5))

    # ---- blades --------------------------------------------------------------------------
    for sign, side in ((+1, "L"), (-1, "R")):
        A, d0, e_in = L.side(sign)
        nA = fr.node(A, f"axle_{side}")
        axle[side] = nA
        # dropout plug (solid)
        p_plug = A + L.s_plug * d0
        fr.add(A, p_plug, rigidify(rod(2 * R_bo), name="plug"), "dropout")
        sec_blade = tube(bl.od, bl.wall, "blade")
        n_seg = lambda length: max(1, int(np.ceil(length / 25.0)))  # noqa: E731
        if L.variant == "crowned":
            z_bot = -L.h_c
            s_bot = (z_bot - A[2]) / d0[2]
            fr.add(p_plug, A + s_bot * d0, sec_blade, "blade", n=n_seg(s_bot - L.s_plug))
            z_mid = -L.h_c / 2
            s_mid = (z_mid - A[2]) / d0[2]
            boss = tube(2 * (R_bo + bw), bw + bl.wall, "boss")
            top = A + s_mid * d0
            fr.add(A + s_bot * d0, top, rigidify(boss, 1.0), "crown", n=2)
            # solid bridge between the bosses: rigid steerer-boss and blade-boss zones, free span between
            c = P.crowned
            bridge = rect(c.bridge_depth, L.h_c, "bridge")
            y_s = r_so + bw  # end of the steerer boss
            y_bb = sign * (abs(top[1]) - (R_bo + bw))  # start of the blade boss
            n_s = fr.node([0, 0, z_mid])
            n_top = fr.node(top)
            n1 = fr.node([top[0], sign * y_s, z_mid])
            n2 = fr.node([top[0], y_bb, z_mid])
            fr.elems.append(Elem(n_s, n1, rigidify(bridge, 1.0), "crown", ref=(0, 0, 1)))
            fr.elems.append(Elem(n1, n2, bridge, "crown", ref=(0, 0, 1)))
            fr.elems.append(Elem(n2, n_top, rigidify(bridge, 1.0), "crown", ref=(0, 0, 1)))
        else:
            fr.add(p_plug, L.arc_start(sign), sec_blade, "blade", n=n_seg(L.s_end - L.s_plug))
            nth = max(2, int(np.ceil(np.degrees(L.theta_bore) / 5.0)))
            pts = [L.arc_point(t, sign) for t in np.linspace(0, L.theta_bore, nth + 1)]
            for a, b in zip(pts[:-1], pts[1:]):
                fr.add(a, b, sec_blade, "bend")
            nth2 = max(1, int(np.ceil(np.degrees(L.beta - L.theta_bore) / 5.0)))
            pts = [L.arc_point(t, sign) for t in np.linspace(L.theta_bore, L.beta, nth2 + 1)]
            stub = rod(bl.od, "solid_stub")
            for a, b in zip(pts[:-1], pts[1:]):
                fr.add(a, b, stub, "crown")
            ids_blade[side] = fr.node(pts[-1])
            assert np.linalg.norm(pts[-1] - np.array([0, sign * L.y_end, L.z_apex])) < 1e-6, pts[-1]
            # web plate: short stiff link from the mitre to the steerer axis
            fr.elems.append(Elem(fr.node(pts[-1]), fr.node([0, 0, L.z_apex]),
                                 rigidify(rect(P.crowned.bridge_depth, 2 * R_bo), 1.0, "plate"),
                                 "crown", ref=(0, 0, 1)))

    # ---- disc tab ------------------------------------------------------------------------
    tab_node = None
    info = {}
    if with_tab:
        tb = disc_tab(L)
        n_b = fr.node(tb["blade_point"], "tab_blade")
        n_f = fr.node(tb["face"], "tab_face")
        # split the blade element at the tab height if needed
        _split_element_at(fr, n_b)
        # rigid link blade -> mounting face
        link = rigidify(box_tube(P.disc.tab_thickness_y, P.disc.tab_height, 3.0, "tab"), name="tab")
        fr.elems.append(Elem(n_b, n_f, link, "tab", ref=(0, 1, 0)))
        tab_node = n_f
        info["tab"] = tb
    return ForkBeam(fr, L, axle, tab_node, info)


def _split_element_at(fr: Frame, node: int):
    p = fr.nodes[node]
    for i, e in enumerate(fr.elems):
        a, b = fr.nodes[e.n1], fr.nodes[e.n2]
        ab = b - a
        t = (p - a) @ ab / (ab @ ab)
        if 1e-6 < t < 1 - 1e-6 and np.linalg.norm(a + t * ab - p) < 1e-6:
            fr.elems[i] = Elem(e.n1, node, e.sec, e.group, e.ref)
            fr.elems.insert(i + 1, Elem(node, e.n2, e.sec, e.group, e.ref))
            return
    return


# ----------------------------------------------------------------------------------------
# load cases + results


def apply_case(fb: ForkBeam, loads, case: str, P=None):
    fr, L = fb.frame, fb.L
    cs = loads.cases[case]
    nL, nR = fb.axle["L"], fb.axle["R"]
    if case in ("static_bending", "braking"):
        F = cs.axle_force_N * np.array(cs.axle_direction, float)
        for n in (nL, nR):
            fr.load(n, list(F / 2) + [0, 0, 0])
        return {"axle_force": F}
    if case == "disc_brake":
        Fb = cs.tyre_braking_force_N
        Rw = L.P.wheel.torque_arm
        Fc = Fb * Rw / cs.pad_effective_radius
        tb = fb.info["tab"]
        fc = Fc * tb["tangent"]
        fa = np.array([-Fb, 0.0, 0.0]) - fc  # wheel equilibrium: the axle also carries the opposite of the caliper force
        fr.load(nL, list(np.array([-Fb / 2, 0.0, 0.0]) - fc) + [0, 0, 0])  # the rotor is on the left: it carries -fc
        fr.load(nR, [-Fb / 2, 0, 0, 0, 0, 0])
        fr.load(fb.tab_node, list(fc) + [0, 0, 0])
        return {"axle_force": fa, "caliper_force": fc, "F_cal": Fc}
    raise KeyError(case)


def run_case(P, mat, loads, case: str, with_tab=True) -> dict:
    fb = build_fork_beam(P, mat, with_tab=with_tab)
    applied = apply_case(fb, loads, case)
    fr = fb.frame
    fr.solve()
    uL, uR = fr.disp(fb.axle["L"]), fr.disp(fb.axle["R"])
    u_ax = 0.5 * (uL + uR)
    peaks: dict[str, float] = {}
    for i, e in enumerate(fr.elems):
        vm = max(fr.element_stress(i)[:2])
        peaks[e.group] = max(peaks.get(e.group, 0.0), vm)
    # blade stress at the crown: blade elements in the top 60 mm of hollow tube
    return dict(
        case=case,
        axle_disp=u_ax,
        axle_defl_x=u_ax[0],
        axle_defl_mag=float(np.linalg.norm(u_ax)),
        peak_vm=peaks,
        mass_kg=fr.mass(),
        applied=applied,
        fork=fb,
    )
