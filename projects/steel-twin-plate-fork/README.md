# Steel twin-plate fork

Parametric chromoly disc-brake fork. The crown is **two flat laser-cut plates**. The steerer and the two
straight blades slide through holes in both plates and are TIG-welded or brazed at the plate faces. The blades
lean back from the axle to the crown, so the **fork offset comes from the blade angle**, not from a bend.

Everything is driven by `PARAMS` in `models/fork.py`; the geometry is in `models/_fork.py` (self-contained, it does
not share code with the titanium fork).

## Baseline

| | |
|---|---|
| Axle to crown | 410 mm (axle to crown-race seat plane, along the steerer axis) |
| Offset | 55 mm (axle is 55 mm ahead of the steerer axis, by construction) |
| Tyre | 700c x 55 (ETRTO 622 bead seat, circular section, OD 732) with 6 mm clearance |
| Steerer | 250 mm cut from Columbus SPTZ17320 (28.6 OD, 2.0 wall for 65 mm, 30 taper, 1.2 wall) |
| Blades | Columbus FBRN16T420DSK002 (28 x 19 oval, 14.5 round tip, 270 taper, 1.2 / 0.9 wall), cut from the top |
| Dropouts | cast plug-style, 11.7 plug, M12 thru-axle: left (disc side, +Y) 10 mm thick with 12 mm hole; right 14 mm thick, M12 thread |
| Hub / axle | 12 x 100 (axle not modelled) |
| Brake | flat mount, 160 mm rotor, left blade, M5 holes at 34 mm spacing |
| Material | chromoly steel, 7850 kg/m3 |

Frame: Z up along the steerer, origin on the steerer axis at the top face of the upper plate (the crown-race seat),
+X forward, +Y left.

## What the page reports

The "Model info" table (via `add_stat`) shows the mass of the whole fork and per group, the blade angle and splay,
blade cut length against the 420 mm stock, the crown stack depth and plate gap, and the minimum tyre-to-fork
distance measured in the CAD (target 6 mm). It also shows the sum of part overlaps, which should be 0. The parts table
shows each part's mass. **Weight is for the modelled metal only**: no weld or braze filler, crown race, star nut, axle
or caliper bolts.

## How it is laid out

- **Blade axis:** a straight line from the axle (at x = offset, y = +-55, z = -axle_to_crown) to the middle of the crown stack
  at x = `blade_x_at_crown`, y = +-`crown_half_spacing`. At the baseline that is 8.0 deg back from the steerer axis and 1.8 deg of
  splay (110 mm between the blades at the axle, 86 mm at the crown).
- **Crown depth:** with `plate_gap = None` the plates stack as deep as the tyre allows. The underside of the lower plate sits
  `tyre_clearance` above the tyre. That gives 5 + 29.5 + 5 = 39.5 mm at baseline. A deeper stack is stiffer. Setting `plate_gap`
  fixes it by hand instead.
- **Steerer:** the thick-wall end sits flush with the underside of the lower plate, so the 65 mm thick section runs up
  through the crown into the headset bearing seat area. 210 mm of steerer is left above the seat plane.
- **Blades:** cut from the large end, so the 14.5 mm tip and the 270 mm taper stay as the drawing. Baseline cut is 378 mm from
  the 420 mm stock, leaving 108 mm of straight oval above the taper (enough to cover the 39.5 mm crown). The bore at the tip is
  sized to the dropout plug plus `braze_gap`. The wall goes 1.2 -> 0.9 mm over 29 mm, stays 0.9 along the taper and thickens to
  1.2 at the tip. That is a simplification of "thickness before tapering".
- **Plates:** a steerer boss (R21, carries a 40 mm crown race) joined to two blade bosses by 20 mm webs. Every concave corner, on the
  steerer side and the blade side, has a fillet of up to R10 (`corner_r`, `corner_r_blade`). The radius is reduced automatically where the web is short, e.g. R7.2 on the 32 in plate, and the page reports the radii used. The open front and back edges between the bosses are the weight relief. Top and bottom plates differ because the blades move
  about 4 mm fore-aft between them. Plate holes are 0.15 mm larger per side than the tube.
- **Flat mount:** two small round bosses (R6) on the rear of the left blade, bolt axes pointing back, 34 mm apart up the leg, each with a 4 mm
  gusset to the blade. Bolt spacing and face distance (21.1 mm behind the leg axis) are Verdone's flat-mount values for a 160 mm rotor; the first
  bolt is 45.1 mm up the leg from the axle. The bosses sit slightly inboard of the leg so the caliper lines up with the rotor plane.

## Laser cutting the plates

`hole_cut = "vertical"` (default) models a standard 2.5D laser cut, square to the plate. Each blade hole is the lofted
section of the tilted tube through the plate thickness, so it is a slightly stretched, slightly skewed oval and the tube slides
straight in. At 8 deg and 5 mm plate the extra hole length is under 1 mm, so a normal laser works and the weld bridges the gap.
`hole_cut = "bevel"` models a tilted-head cut parallel to the blade axis, for a tighter fit. Both give zero interference with the tubes.
The `plate-4mm` variant is lighter (about 35 g), and `tyre-45` shows how the crown deepens when the tyre is smaller.

## Variants

`bevel-cut`, `plate-4mm`, `tyre-45`, `crown-drum` and `32in-tapered` (see `project.toml`).

**`32in-tapered`:** 32 in wheel (686 mm bead seat) with a 62 mm (2.4 in) tyre, 814 mm OD, 65 mm offset, and the tapered steerer
from drawing TBE-STR-28.6-1.5-39.8-2.4-450: 28.6 OD / 25.4 ID above a 60 mm taper, a welded Ø50 race ring, and 50 mm of Ø39.8 x 2.4
below it. The 50 mm section runs through both plates and the ring seats on the top plate, so the crown stack is fixed at 50 mm
(5 + 40 + 5), not sized from the tyre. Axle-to-crown is therefore chosen from the tyre: 462 mm gives 6.7 mm to the tyre against
the 6 mm target (461 would give about 5.7). The steerer boss grows to R28 for the ring. The steerer is cut to 200 mm (`tp_total_len`), i.e. 150 mm above the seat plane. At 462 mm the blade has to be cut to 431 mm, longer than the 420 mm Columbus
stock, so this variant assumes the same blade section in a 480 mm length. That is an assumption, not a catalogue part.

## Headset context and the crown drum

For the straight steerer the 3D view also shows the **lower headset cup** (46 mm at its widest, tapering to the tube) and the bottom
of a **36 mm head tube**. They are context only (`options={"drawing": False}`): each has its own show/hide checkbox in the viewer, and
they are left out of the drawings, the mass and the page's size. `race_stack` (8 mm, an assumption) is the gap from the top of the upper
plate to the underside of the cup, i.e. the crown race and its seal.

Seen from the side, the crown is two 5 mm plates, which looks thin under a 36 mm tube and a 46 mm cup. The proposal, in variant
**`crown-drum`**, is a **drum tube between the plates**: 38 x 1.2 mm, 29.5 mm tall, butt-welded to the inner face of each plate around the
steerer (3.5 mm clear of it). The crown then reads as a 38 mm column, the middle of the 36 / 38 / 46 mm sequence, with the
stack the same 39.5 mm tall as before.

What it does structurally (from section properties, not FEA):

- It closes the open space between the plates into a box. Bending from the steerer is reacted by the plates acting through the drum as
  well as through the steerer, so it takes load off the steerer-to-plate welds, the usual cracking place.
- Its bending inertia is about 1.6x that of the steerer's thick end (the page reports the ratio), for 32 g (1017 g total, +32 g).
- It stiffens the plates against being pulled apart by braking loads on the blades.
- It adds two circular weld seams per plate, and the plate/drum seam must be sealed or drained: it is a closed cavity around the steerer.

Options if 38 mm looks wrong: `drum_od` up to 40 mm (plate boss is R21, so at most about 40 mm before the drum overhangs it), or
`drum_wall` 1.6 for more stiffness. A conical drum (wider at the top plate) would flow better into the cup, but it needs a spun or machined part.
Not modelled: crown race, bearing, or the clearance between the headset cup and the head tube's own wall.

## ASSUMPTIONS to check

- Dropout geometry is a guess from the photo: eye OD 28, web 8 mm, neck length 38 mm from axle to blade end, plug 22 mm long, no
  slots or ribs. The dropout mass is taken as 156 g per pair (supplied; `dropout_pair_mass_g`), split between left and right by CAD volume. Set it to `None` to use the CAD volume (about 205 g). The
  seller says "left" = 12 mm hole / 10 mm thick, "right" = M12 thread / 14 mm thick, taken here as the rider's left and right.
- The blade major axis (28) is taken fore-aft; the drawing does not say which way the oval faces.
- Wheel and tyre are modelled as a circular-section torus (width 55). Real 700 x 55 tyres vary and can be larger than the label.
- Axle sits on the blade axis (no dropout axle offset). The thru-axle thread is not modelled (M12 x 1.5 tap drill 10.5).
- Flat mount: the bolt line follows the leg, and the rotor plane (40.4 mm from the hub centre) are assumptions. The front
  flat-mount standard may differ from the rear one (SRAM lists a different spacing for front); check against the caliper and rotor before cutting.
- Crown race: the plate is flat with a 40 mm boss. A press-fit race seat (30 mm) on a 28.6 steerer needs a crown race for that
  diameter, or a spigot ring; not modelled.
- Fatigue, welding and heat treatment are not assessed. Do not build from this without engineering review.
