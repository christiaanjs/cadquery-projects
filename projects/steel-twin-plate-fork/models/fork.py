"""Steel (chromoly) disc fork with a twin-plate crown: laser-cut plates that the steerer and straight blades slide into.

The blades lean back from the axle to the crown; that angle (not a bend) makes the offset.  Everything is
driven by PARAMS: axle-to-crown, offset, tyre size/clearance, tubing spec.  Units: mm.  Z up = steerer axis,
origin at the crown-race seat (top of the upper plate), +X forward, left (disc side) = +Y.  See README.md.
"""

import math

import cadquery as cq
from _fork import (
    RHO_CHROMOLY,
    build_all,
    headset,
    is_unicrown,
    round_blade_length,
    tyre_full,
    tyre_sector,
)

PARAMS = {
    # --- fork geometry ---------------------------------------------------------------------------
    "axle_to_crown": 410.0,     # axle centre to crown-race seat plane, along the steerer axis
    "offset": 55.0,             # steerer axis to axle, perpendicular
    "hub_width": 100.0,         # 12x100 thru-axle: dropout inner faces
    # --- tyre: 700c x 55 ------------------------------------------------------------------------
    "tyre_width": 55.0,
    "tyre_bead_dia": 622.0,
    "tyre_od": None,            # overall diameter; None = bead seat + 2 x width (circular section)
    "tyre_clearance": 6.0,      # radial and lateral gap kept to the tyre (circular section assumed)
    # --- steerer: Columbus SPTZ17320 (28.6, 2.0 -> 1.2), cut from 320 to steerer_length ---------
    "steerer_style": "straight",  # straight | tapered (see tp_* below)
    "steerer_length": 250.0,
    "steerer_od": 28.6,
    "steerer_wall_thick": 2.0,
    "steerer_thick_len": 65.0,
    "steerer_taper_len": 30.0,
    "steerer_wall_thin": 1.2,
    # --- tapered steerer: drawing TBE-STR-28.6-1.5-39.8-2.4-450 with its Ø50 race ring ----------
    "tp_total_len": 450.0,
    "tp_top_od": 28.6,
    "tp_top_id": 25.4,
    "tp_lower_od": 39.8,
    "tp_lower_wall": 2.4,
    "tp_lower_len": 50.0,       # large-OD section below the ring, runs through both plates
    "tp_ring_od": 50.0,
    "tp_ring_t": 5.0,           # 3 straight + 2 chamfer
    "tp_ring_chamfer_od": 45.0,
    "tp_ring_straight": 2.0,    # large-OD tube between the ring and the taper (7 mm in the drawing)
    "tp_taper_len": 60.0,
    # --- crown style: plates (twin plate) | unicrown (bent round blades into a conical head) -------
    "crown_style": "plates",
    "uni_bend_r": 80.0,         # blade bend centreline radius (Columbus drawings: R80)
    "uni_end_straight": 10.0,   # straight run from the end of the bend into the head (drawings: 10)
    "uni_cone_od_top": 46.0,    # head cone: OD at the seat plane (wide end) / at its lower edge
    "uni_cone_od_bottom": 36.0,
    "uni_head_h": 36.0,         # head height; None = as deep as the tyre allows (capped by uni_head_h_max)
    "uni_y_extra": 6.0,         # extra half-spacing of the blades at the crown (bend sweeps toward the tyre)
    "uni_wall": 1.5,
    "uni_cap_t": 3.0,           # flange on top of the cone (crown race seat)
    "uni_head_h_max": 60.0,
    # --- round blades for the unicrown (None = the oval plate-crown blade below) -------------------
    "blade_profile": "oval",    # twin-plate blades: "oval" (default) or "round" (uses the blade_round_od / blade_tip_* / blade_wall_top_len set)
    "blade_round_od": None,     # thick-end OD (25.4 or 28.6)
    "blade_tip_straight": 0.0,  # straight tip length before the taper starts
    "blade_tip_bore": None,     # bore of the tip insert zone (None = tip OD minus the thin wall)
    "blade_wall_top_len": 200.0,   # thick-wall zone length, measured from the top of the stock
    # --- blades: Columbus FBRN16T420DSK002 (28x19 oval -> 14.5 round, 420 stock) ------------------
    "blade_major": 28.0,        # fore-aft
    "blade_minor": 19.0,        # lateral
    "blade_tip_od": 14.5,
    "blade_taper_len": 270.0,
    "blade_stock_len": 420.0,
    "blade_wall_top": 1.2,
    "blade_wall_taper": 0.9,
    "blade_wall_transition": 29.0,
    "blade_top_protrusion": 2.0,   # blade end above the seat plane, measured along the axis
    # --- dropouts: cast plug-style, M12 thru-axle, sold as a pair ---------------------------------
    "plug_dia": 11.7,
    "plug_len": 22.0,           # ASSUMPTION
    "braze_gap": 0.2,           # radial gap plug -> blade tip bore
    "dropout_eye_od": 28.0,     # ASSUMPTION
    "dropout_neck": 38.0,       # ASSUMPTION: axle to blade end along the blade axis
    "dropout_web_t": 8.0,       # ASSUMPTION: web between boss and plug (boss is the full 10 / 14 mm)
    "dropout_pair_mass_g": 156.0,  # supplied pair mass (replaces the CAD volume estimate; None = use CAD)
    "dropout_thick_left": 10.0, # plain 12 mm through hole
    "dropout_thick_right": 14.0,# M12 threaded
    "axle_hole_left": 12.0,
    "axle_hole_right": 10.5,    # M12x1.5 tap drill (thread not modelled)
    # --- crown plates ------------------------------------------------------------------------
    "plate_t": 5.0,
    "plate_gap": None,          # None: as deep as the tyre clearance allows
    "hole_cut": "vertical",     # vertical: laser cut square to the plate; bevel: head tilted to the blade axis
    "hole_gap": 0.15,           # radial clearance tube -> hole
    "steerer_boss_r": 21.0,     # carries a 40 mm crown race
    "blade_rim": 6.0,
    "web_w": 20.0,
    "corner_r": 10.0,           # fillet on the steerer side of each web
    "corner_r_blade": 10.0,     # fillet where each web meets its blade boss
    "blade_x_at_crown": 0.0,    # blade axis x at the middle of the crown stack
    "crown_half_spacing": None, # None: tyre half width + clearance + blade half minor axis
    # --- crown drum: optional thin-wall tube between the plates (None = off) ----------------------
    "drum_od": None,            # diameter at the top plate
    "drum_od_bottom": None,     # diameter at the lower plate (None = same: cylinder)
    "drum_wall": 1.2,
    # --- headset context (viewer only, not in drawings or mass) -----------------------------------
    "headset": True,
    "race_stack": 1.0,          # cup sits this far above the crown (plate top, or the race ring on a tapered steerer)
    "cup_od": 46.0,
    "cup_bore": 32.0,
    "cup_h": 14.0,
    "ht_od": 36.0,
    "ht_wall": 1.5,
    "ht_len": 165.0,
    "tp_cup_od": 56.0,          # tapered steerer: cup widest point / bore, head tube OD
    "tp_cup_bore": 42.0,
    "tp_ht_od": 46.0,
    "tp_ht_len": 135.0,         # tapered-steerer head tube length
    # --- flat-mount disc brake (160 mm rotor, left blade) ---------------------------------------
    "fm_face": 21.075,          # Verdone flat mount, 160 rotor: caliper face this far behind the leg axis
    "fm_bolt1": 45.116,         # first bolt, measured up the leg from the axle
    "fm_spacing": 34.0,
    "fm_boss_r": 6.0,           # small round bosses on the rear of the leg
    "fm_boss_h": 8.0,
    "fm_gusset_t": 4.0,         # thin gusset from each boss to the blade
    "fm_drill": 4.2,            # M5 tap drill
    "fm_hole_depth": 6.5,
    "rotor_y": 40.4,            # ASSUMPTION: rotor mid-plane from the hub centre (100 mm hub)
    # --- material ---------------------------------------------------------------------------------
    "density": RHO_CHROMOLY,
}

COLOURS = {
    "steerer": "#9aa3ad", "plate_top": "#c9893b", "plate_bottom": "#c9893b", "blade_0": "#b7bcc4",
    "blade_1": "#b7bcc4", "dropout_left": "#6b7782", "dropout_right": "#6b7782", "flat_mount_tab": "#d6a24a", "crown_drum": "#7fa6c9", "crown_cone": "#c9893b",
}


def build(**kw):
    p = dict(PARAMS)
    p.update(kw)
    L, parts, tinfo = build_all(p)
    rho = p["density"]

    masses = {}
    dp = p["dropout_pair_mass_g"]
    cad_do = sum(parts[k].Volume() for k in ("dropout_left", "dropout_right"))
    for name, shape in parts.items():
        opts = {"color": COLOURS[name], "density": rho}
        if dp is not None and name.startswith("dropout"):   # weighed pair, split by CAD volume
            opts = {"color": COLOURS[name], "mass_g": dp * shape.Volume() / cad_do}
        masses[name] = opts.get("mass_g", shape.Volume() * 1e-9 * rho * 1000.0)
        show_object(shape, name=name, options=opts)

    # Tyre clearance
    tyre = tyre_full(p, L)
    allv = cq.Compound.makeCompound(list(parts.values()))
    gap = tyre.distance(allv)
    if p["headset"]:
        cup, ht = headset(p)
        hs = {"color": "#5b6b7a", "alpha": 0.45, "drawing": False}
        show_object(cup, name="headset_cup_lower", options=hs)
        show_object(ht, name="head_tube", options=hs)
    show_object(tyre_sector(p, L), name="tyre_700x55", options={"color": "#2b2b2b", "alpha": 0.3})

    # Interference checks between parts that should only touch
    def ov(a, b):
        return parts[a].intersect(parts[b]).Volume()

    uni = is_unicrown(p)
    if uni:
        overlaps = {
            "steerer/cone": ov("steerer", "crown_cone"),
            "blades/cone": sum(ov(b, "crown_cone") for b in ("blade_0", "blade_1")),
            "blades/steerer": sum(ov(b, "steerer") for b in ("blade_0", "blade_1")),
            "plug/blade": ov("dropout_left", "blade_0") + ov("dropout_right", "blade_1"),
        }
    else:
        overlaps = {
            "steerer/plates": ov("steerer", "plate_top") + ov("steerer", "plate_bottom"),
            "blades/plates": sum(ov(b, pl) for b in ("blade_0", "blade_1") for pl in ("plate_top", "plate_bottom")),
            "plug/blade": ov("dropout_left", "blade_0") + ov("dropout_right", "blade_1"),
        }

    total = sum(masses.values())
    grp = {
        "Steerer": masses["steerer"],
        "Blades (pair)": masses["blade_0"] + masses["blade_1"],
        "Dropouts (pair)": masses["dropout_left"] + masses["dropout_right"],
    }
    if uni:
        grp["Crown cone"] = masses["crown_cone"]
    else:
        grp["Crown plates (pair)"] = masses["plate_top"] + masses["plate_bottom"]
    grp["Flat-mount tab"] = masses["flat_mount_tab"]
    if "crown_drum" in masses:
        grp["Crown drum"] = masses["crown_drum"]

    steer_above = (p["tp_total_len"] if p["steerer_style"] == "tapered" else p["steerer_length"]) - L.depth
    stat = add_stat  # noqa: F821 (injected by cqp)
    stat("Material", f"chromoly steel, {p['density']:.0f} kg/m3")
    stat("Fork mass (tubes, crown, dropouts, tab)", round(total), "g")
    stat("  Steerer", round(grp["Steerer"]), "g")
    stat("  Blades, pair", round(grp["Blades (pair)"]), "g")
    stat("  Dropouts, pair", round(grp["Dropouts (pair)"]), "g" + (" (supplied)" if dp is not None else ""))
    if uni:
        stat("  Crown cone", round(grp["Crown cone"]), "g")
    else:
        stat("  Crown plates, pair", round(grp["Crown plates (pair)"]), "g")
    stat("  Flat-mount tab", round(grp["Flat-mount tab"]), "g")
    if "crown_drum" in masses:
        stat("  Crown drum", round(masses["crown_drum"]), "g")
        mid = (p["drum_od"] + (p["drum_od_bottom"] or p["drum_od"])) / 4   # mean outer radius
        ro, ri = mid, mid - p["drum_wall"]
        so, si = p["steerer_od"] / 2, p["steerer_od"] / 2 - p["steerer_wall_thick"]
        stat("Crown drum / steerer bending inertia (mid-height vs thick end)", round((ro**4 - ri**4) / (so**4 - si**4), 1), "x")
        stat("Crown drum", f"OD {p['drum_od']:g} (top) / {(p['drum_od_bottom'] or p['drum_od']):g} (bottom) x {p['drum_wall']:g} wall, {L.gap:g} mm between the plates")
    stat("Not included", "weld/braze filler, crown race, star nut, axle, caliper bolts")
    stat("Axle to crown", p["axle_to_crown"], "mm")
    stat("Offset", p["offset"], "mm")
    stat("Blade angle from steerer axis (fore-aft)", round(L.theta, 2), "deg")
    stat("Blade splay (lateral lean, each)", round(L.splay, 2), "deg")
    if uni:
        used = round_blade_length(p, L)
        u = L.uni[1]
        stat(f"Blade length used (of {p['blade_stock_len']:g} stock)", round(used, 1),
             "mm" if used <= p["blade_stock_len"] else "mm  EXCEEDS STOCK")
        stat("Blade section", f"round {p['blade_round_od']:g} -> {p['blade_tip_od']:g}, bend R{p['uni_bend_r']:g}")
        stat("Bend angle / straight run into the head", f"{math.degrees(u['alpha']):.1f} deg / {u['l_end']:.1f} mm")
        stat("Straight leg: tip to start of bend", round(u["a_t"] - L.s_sh, 1), "mm")
        stat("Head cone", f"OD {p['uni_cone_od_top']:g} top / {p['uni_cone_od_bottom']:g} bottom, {L.depth:g} mm tall, {p['uni_wall']:g} wall")
    else:
        straight = L.blade_cut - p["blade_taper_len"] - p["blade_tip_straight"]
        stat(f"Blade cut length (from {p['blade_stock_len']:g} stock)", round(L.blade_cut, 1),
             "mm" if L.blade_cut <= p["blade_stock_len"] else "mm  EXCEEDS STOCK")
        stat("Blade straight length above taper", round(straight, 1), "mm")
        stat("Blade centre spacing at axle / crown", f"{2 * L.y_axle:.0f} / {2 * L.y_crown:.0f}", "mm")
        stat("Crown stack depth / plate gap", f"{L.depth:.1f} / {L.gap:.1f}", "mm")
    stat("Steerer above seat plane", round(steer_above, 1), "mm")
    stat("Steerer", "tapered 28.6 -> 39.8 with Ø50 race ring" if p["steerer_style"] == "tapered" else "straight 28.6")
    stat("Tyre", f"bead seat {p['tyre_bead_dia']:g} x {p['tyre_width']:g}, OD {2 * L.tyre_rc + p['tyre_width']:g} (circular section)")
    stat("Min gap tyre to fork (CAD)", round(gap, 1), "mm" if gap >= p["tyre_clearance"] - 0.05
         else "mm  BELOW TARGET")
    if not uni:
        stat("Plate hole cut", p["hole_cut"])
        stat("Plate web fillets, blade side / steerer side", " | ".join(f"{k}: {a:g} / {b:g}" for k, (a, b) in L.fillets.items()), "mm")
    stat("Part overlaps (should be 0)", round(sum(overlaps.values()), 2), "mm3")

    print(f"mass {total:.0f} g: " + ", ".join(f"{k} {v:.0f}" for k, v in grp.items()))
    print(f"blade angle {L.theta:.2f} deg, splay {L.splay:.2f} deg, crown depth {L.depth:.1f}, tyre gap {gap:.2f}, "
          f"overlaps {overlaps}")
    return None


build(**PARAMS)
