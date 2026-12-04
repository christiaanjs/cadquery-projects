# forkfea - parametric titanium disc-brake fork: CAD + beam + FEA

Generates a parametric 3Al-2.5V fork (two crown variants), meshes it, runs linear-static CalculiX analyses for
three load cases and reports stresses per region (CWSR body, every weld HAZ band, bend outer), axle deflection
and mass, so design variants can be **compared**. It is not a certification tool.

> **Read this first - the loads are user-supplied and unverified.** ISO 4210-6 is paywalled and the PDF supplied
> earlier was a 12-page preview that stops before clause 5. The forces in `fork/loads.yaml` were supplied by the
> project owner from TBIS 4210-6:2025 (Taiwan's bicycle industry standard, which adapts the ISO text). They have
> **not** been checked against ISO 4210-6:2023 and must not be quoted as the standard's values; check them before
> using any result for compliance. Pass/fail criteria (ISO 4210-2 clause 4.9) are not applied. The force set is
> chosen by `test.bicycle_class` in `params.yaml` (`city_trekking` 1000 N default, `mountain` 1500 N, `racing`
> 1200 N static bending; override with `--set test.bicycle_class=mountain`; the run tag does not include the class,
> so use a separate `--out` per class). The braking case reuses the static-bending magnitude (ASSUMPTION), the
> disc case is 1000 N rearward on a 368 mm torque arm (`wheel.torque_arm`, 700c) plus the caliper reaction at the
> mount (pad friction radius is an ASSUMPTION). Fatigue, impact, torsion and tensile figures are recorded in
> `loads.yaml` but not modelled.

## Install

```bash
pip install -e ".[dev]"        # cadquery, gmsh, meshio, pyvista, scipy, pyyaml, matplotlib, pytest, ruff
sudo apt-get install calculix-ccx libglu1-mesa libosmesa6   # ccx solver; GLU for gmsh; OSMesa for headless PyVista
```

Developed against CalculiX 2.21, Gmsh 4.15, CadQuery 2.8, Python 3.13.

## Run

```bash
python -m forkfea beam                                    # Milestone 1: beam-model table (no CAD/FEA)
python -m forkfea cad                                     # Milestone 2: build both variants, STEP + PNG previews
python -m forkfea run --variant unicrown --blade-wall 1.4 # Milestone 3: mesh + solve all load cases, per-region table
python -m forkfea run --variant crowned --cases braking --scale 1.4     # coarser/faster (scale multiplies element size)
python -m forkfea converge --variant unicrown --blade-wall 1.4 --bend-radius 110   # Milestone 4
python -m forkfea sweep --steel-ref                       # Milestone 5: full matrix -> results/summary.csv, report.md
python -m forkfea sweep --combos my_combos.yaml           # any list of override dicts, e.g. [{variant: unicrown, haz.width: 8}]
python -m forkfea report                                  # rebuild summary.csv / report.md from stored runs
pytest -q tests/test_fork_*.py
```

Any parameter can be overridden: `--set haz.width=8 --set unicrown.head_od=46`. `--bend-radius` and
`--blade-wall` are shortcuts. `--preset drawing` applies `fork/presets/drawing.yaml` (the manufacturer drawing's dimensions, see below); the run tag then ends in `_drawing`. Outputs: `fork/results/` (`summary.csv`, `regions.csv`, `report.md`, `figures/`,
`runs/*.json`, `convergence.md`); meshes, `.inp`, `.dat` and STEP files are in `fork/results/work/` and `fork/build/`
(git-ignored).

## Files

| file | content |
|---|---|
| `fork/params.yaml` | **every dimension** (geometry, welds/HAZ, mesh sizes). No dimension is hard-coded in code. |
| `fork/materials.yaml` | CWSR, annealed (HAZ) and 4130 reference properties |
| `fork/loads.yaml` | load cases (user-supplied, unverified) |
| `forkfea/geometry.py` | analytic layout shared by beam model, CAD and mesher |
| `forkfea/beam.py` | 3D Euler-Bernoulli frame solver + fork beam model (tests: hand cantilever, equilibrium, symmetry) |
| `forkfea/cad.py` | CadQuery model of both variants, weld-line extraction, STEP export |
| `forkfea/mesh.py` | Gmsh meshing (quadratic tets), HAZ / bend_outer / boundary classification, `.msh` with named physical groups |
| `forkfea/solve.py` | CalculiX `.inp` writer, runner, `.dat` parser, per-region table |
| `forkfea/run.py`, `converge.py`, `report.py`, `render.py`, `cli.py` | orchestration, convergence study, report, plots, CLI |

## Model definition

* Frame: origin on the steerer axis at the **crown-race seat plane**, +Z up along the steerer axis, +X forward, +Y left
  (left blade carries the disc tab). The fork is built in this steerer frame, so the head angle is irrelevant.
* `axle_to_crown` is the distance from the axle centre to the seat plane **along the steerer axis**; `offset` is the
  perpendicular distance of the axle from that axis. Blades are straight and raked (unicrown: with a circular bend).
* Blade centre-line spacing is `blades.centre_spacing` if set, else `max(tyre needs, hub needs)`: tyre half-width + clearance + blade radius, or hub half-width + 3 mm.
* `crowned`: machined crown = steerer boss + two blade bosses + a solid bridge, sockets run the full crown height,
  integral crown-race seat boss on top. `unicrown`: blades bend inward (centre-line radius `bend_radius`, angle derived
  from the radius so the centre-line reaches `head_od/2 - head_inset` from the axis) and are **welded into a hollow
  central head** (`head_od` x `head_height`, wall `unicrown.head_wall`, steerer through it) that carries the Ø30 race-seat
  spigot on top (as in the manufacturer drawing). The head's underside is cut by a circular tyre-clearance envelope (a torus
  around the wheel centre of tube radius tyre half-width + `tyre_clearance`), so the bottom is an arch over the tyre. The
  blade bore stops where the tube clears the steerer. The 2.0 mm head wall is an ASSUMPTION.
* Wall thinning: the bore of each unicrown bend is offset toward the outside of the bend by `factor * wall`, so the outer
  wall is `(1 - factor) * wall`.
* Dropouts (`dropout.style`): `forged` (default) = funnel flaring to Ø`top_diameter` at the weld plane (the blade butts on
  it; the weld line is the blade-OD circle) over a round Ø`boss_diameter` boss round the axle, flat inner face at the
  hub width, axle bore; `plug` = the earlier plain round plug of the blade OD.
* Disc: simplified flat-mount tab on the left blade at `caliper_angle` / `mount_radius` from the axle.
* HAZ: every element whose centroid lies within `haz.width` of a weld line gets the annealed material and belongs to
  the HAZ band of the nearest weld (`haz_<weld>`). Weld lines are analytic rings (tube/plug, tube/crown, steerer/crown)
  or the edges of the fused body shared by two parts. `bend_outer` is an overlay set (outer half of the hollow bend).
* Boundary conditions: each headset bearing is a rigid ring on the steerer seat band (width `bearings.width`) whose
  reference node is pinned in X/Y (and Z at the lower bearing); rotation is free except about Z at the upper ring (stem
  clamp). Each dropout bore is a rigid body with a reference node at the axle; the axle load is split 50/50. The
  caliper reaction acts on the rigid tab face. The beam model uses the same idealisation.
* Loads: `static_bending` and `braking` apply a fore-aft force at the axle (forward / rearward). `disc_brake`: rearward
  force F at the axle plus caliper reaction `F * R_wheel / r_pad`, tangential to the rotor at the tab.

## Mesh

Quadratic tetrahedra (C3D10) from Gmsh, sizes from `mesh.*` (finer near weld lines and bends). **Honest note on the
through-wall requirement:** an isotropic tet mesh with three elements through a 1.2-1.4 mm wall over a 400 mm blade
needs several million elements and does not fit in memory here. The meshes used have a mean edge length about twice
the wall; the tool measures how many tets a radial line through the blade wall actually crosses (reported per run in the
report's Mesh table), which is the number to look at, and it is **not** a guaranteed 3. Global quantities (axle
deflection, body stress) converge; weld-toe peaks do not (below). The finest mesh that solves with the direct solver on a
16 GB machine is `--scale 1.0` (~190k tets for the unicrown, ~11 GB; `mesh.refine_dist` 9 mm and `mesh.size_head` 1.4 mm keep it in that range).

## How to read the results

* **Utilisation** = peak von Mises / yield of the region's own material (725 MPa CWSR, 485 MPa annealed HAZ). It is a
  linear-elastic, single-load-case ratio. 1.0 means the peak equals yield; it is **not** a fatigue life or safety factor.
  Because the loads are unverified, compare variants rather than reading absolute values.
* Peaks are integration-point values, not extrapolated nodal values, and exclude elements within `post.exclude_mm` of
  a constraint or load introduction (St. Venant keep-out; the raw peak is kept in `regions.csv`).
* **Weld toe singularity:** welds are bonded material, so the toe is a sharp re-entrant corner and the *raw* peak grows
  without bound as the mesh is refined (see `convergence.md`). The **hot-spot** peak leaves out elements closer than
  `post.toe_exclude_mm` to the weld line and is the more comparable number. Neither is a fatigue assessment.
* Beam vs solid axle deflection should agree to within ~15%; the sweep reports the ratio for every case.

## What is simplified

Welds are bonded (no weld geometry, no fillets, no gaps); no residual stress; linear elastic, small displacements; no
fatigue assessment; HAZ is a geometric band with annealed yield (elastic properties unchanged); the wheel is not
modelled (axle load split 50/50 between dropouts); bearings, crown race and stem are idealised as above; crown,
dropout, tab and race-seat shapes are my own simplified designs (every such dimension is marked ASSUMPTION in
`params.yaml`). The 4130 reference is the same geometry in steel and only shows the stiffness ratio.

## ASSUMPTIONs that were needed (not in the brief - please review)

`tyre_clearance`, `dropout.*`, `bearings.lower_offset` and `bearings.width`, all `crowned.*` crown dimensions,
`race_seat.*`, `unicrown.solid_end_margin`, `disc.*` tab geometry, pad friction radius, `test.bicycle_class` default,
`post.*`, mesh sizes. The baseline values you specified (steerer, blades, 410 / 55 / 100 mm, 110 mm bend radius,
HAZ 10 mm, 12 % thinning, materials) are unchanged.

## Known issues / open items

- **One unexplained bad solve.** During the sweep, one 4130-steel `disc_brake` solve returned absurd
  stresses (body peak about 143,000 MPa) with normal displacements. Two re-runs of the same case gave
  1,378 MPa (body) and 2,166 MPa (HAZ), consistent with the titanium runs, and the committed steel
  result is the clean re-run. The cause was not found. Cross-check any single result against its
  siblings (static_bending and braking must be identical; titanium and steel stresses nearly equal for
  the same geometry) before trusting it.
- **Tyre clearance.** With a 55 mm tyre (see `projects/titanium-fork/README.md`), the unicrown R110 and
  R130 bends overlap the tyre section; crowned clears by 9.6 mm and unicrown R90 by 0.4 mm. The
  baseline dimensions were not changed.

- **Head wall sweep (drawing preset, `unicrown.head_wall`):** the 2 mm wall is too thin - body peaks 1,179 MPa and head weld
  band 2,213 MPa under static bending (yield 725 / 485 MPa). Mass / static-bending body peak / worst weld-band peak:
  2 mm 1,232 g / 1,179 / 2,213 MPa; 3 mm 1,257 g / 1,101 / 830; **4 mm 1,281 g / 443 / 566 (ring_steerer)**; 5 mm 1,303 g / 453 / 555;
  solid 1,398 g / 445 / 535 MPa. From 4 mm the body is under yield for static bending and the peak moves to the
  steerer / race-seat weld band (about 1.15 x the annealed yield); more wall than 4 mm buys little. The disc-brake case
  stays above yield in every variant (body 1,400-4,400 MPa), so the case itself (1000 N rearward + caliper reaction at
  the tab) is the limiting one. Single linear load cases: compare, do not certify. The 2 mm numbers keep rising with mesh
  refinement (peaks at the head's bottom rim, where the tyre-clearance cut leaves a knife-edge against the blade tube).
- **gmsh abort:** the high-order optimiser aborts (uncatchable) for some `mesh.size_head` values on this geometry; with it
  off, the quadratic elements invert. The head-wall runs therefore use `size_head` 1.5 (2, 3, 5 mm), 1.6 (4 mm) and 2.0 (solid),
  chosen by trial; the tag of each run does not record it.
- **Static bending vs braking differ slightly for some unicrown configs** (R130 w1.2: 17.79 vs 17.71 mm; R130 w1.4:
  16.55 vs 15.81 mm), though the two cases are the same load with opposite sign and the model is linear; the crowned and
  other unicrown cases agree exactly. Cause not found (suspect the solver or mesh state on those two runs).
- **Mesh fallback:** if gmsh rejects the surface mesh ("overlapping facets"), `mesh_fork` retries with MeshAdapt/Delaunay;
  the algorithm used is stored in the mesh stats (`algorithm_2d`). `unicrown_w1.4_R90` needed it.
- **Preset values:** the drawing preset's axle-to-crown / offset were set to 410 / 55 at the user's request, so the preset
  is no longer a literal copy of the drawing's 405 / 50.

## Manufacturer-drawing preset

`fork/presets/drawing.yaml` holds the parameters read off the manufacturer drawing "Ti Gravel Fork D28.6-405-50 D(FM)
(M12 axle)": steerer 28.6 x 1.55 (straight), blades 31.8 x 1.55, axle-to-crown 410, offset 55 (drawing says 405 / 50; set to the project default on request), hub 100, 700x55C tyre
(722 OD, 71.4 clearance circle), unicrown R100 into a Ø50 x 46 head with a Ø30 x 10 race-seat spigot, forged dropouts
(Ø38 top, Ø34.9 boss, Ø12.1 axle), 300 mm of steerer above the seat plane. Interpretations to confirm: R100 is taken as
the blade **centre-line** radius; the blade spacing (136.2 centre to centre) is scaled off the picture; the Ø50 head is
modelled hollow with a 2.0 mm wall (assumed) and a circular tyre-clearance cut underneath. Drawing features **not modelled**: flat-mount hole pattern and the 7.5 deg tab angle, mid-blade and
R5/R80 eyelets, the Ø6.3 cable hole, M12x1.5 thread detail. Viewer variant `drawing`; FEA: `python -m forkfea run
--preset drawing` (run: `unicrown_w1.55_R100_drawing` in the report). The preset also sets `mesh.size_head: 1.5`, because 1.4 makes the gmsh high-order optimiser abort on this geometry.
