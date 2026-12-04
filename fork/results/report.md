# Titanium fork - variant comparison report

> **Loads are user-supplied and UNVERIFIED against ISO 4210-6.** The forces in `fork/loads.yaml` come from TBIS 4210-6:2025 as supplied by the project owner; they have not been checked against a licensed copy of ISO 4210-6:2023. Bicycle class used: **city_trekking**. Pass/fail criteria (ISO 4210-2 cl. 4.9) are not applied. Use the tables to *compare variants*, not to judge compliance.

Linear elastic, welds modelled as bonded material, no residual stress, no fatigue assessment. Utilisation = peak von Mises / yield of the region's material (725 MPa CWSR, 485 MPa annealed HAZ). Peaks are integration-point values (not extrapolated) and exclude a keep-out zone around constraints and load introduction (`post.exclude_mm`); `regions.csv` also carries the raw peaks. The bonded weld toe is a stress singularity, so the *raw* HAZ peak keeps growing with mesh refinement (see Mesh convergence); the *hot-spot* peak additionally leaves out elements closer than `post.toe_exclude_mm` to the weld line.

Load cases (city_trekking): static_bending 1000 N, braking 1000 N (assumed equal to static bending), disc_brake: 1000 N rearward on the torque arm.


## Summary - static_bending

| configuration | mass (g) | axle defl. solid (mm) | beam (mm) | beam/solid | CWSR body peak (MPa) | util. | worst HAZ peak, raw (MPa) | HAZ band | HAZ util. | HAZ hot-spot peak (MPa) | hot-spot util. | bend_outer peak (MPa) | bend util. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| crowned t=1.2 | 1077 | 16.96 | 17.18 | 1.01 | 321 | 0.44 | 381 | blade_R_crown | 0.79 | 289 | 0.60 |  |  |
| crowned t=1.4 | 1142 | 15.94 | 16.26 | 1.02 | 321 | 0.44 | 335 | blade_L_crown | 0.69 | 262 | 0.54 |  |  |
| unicrown t=1.2 R=90 | 1012 | 19.24 | 17.47 | 0.91 | 1461 | 2.02 | 1351 | blade_L_head | 2.79 | 1351 | 2.79 | 355 | 0.49 |
| unicrown t=1.2 R=110 | 1020 | 18.55 | 17.36 | 0.94 | 1304 | 1.80 | 1410 | blade_L_head | 2.91 | 1410 | 2.91 | 324 | 0.45 |
| unicrown t=1.2 R=130 | 1026 | 17.79 | 17.29 | 0.97 | 1569 | 2.16 | 1225 | blade_L_head | 2.52 | 1225 | 2.52 | 309 | 0.43 |
| unicrown t=1.4 R=90 | 1071 | 17.79 | 16.60 | 0.93 | 1585 | 2.19 | 1287 | blade_R_head | 2.65 | 1287 | 2.65 | 288 | 0.40 |
| unicrown t=1.4 R=110 | 1078 | 17.21 | 16.52 | 0.96 | 1318 | 1.82 | 1402 | blade_L_head | 2.89 | 1402 | 2.89 | 268 | 0.37 |
| unicrown t=1.4 R=130 | 1084 | 16.55 | 16.47 | 1.00 | 1587 | 2.19 | 1205 | blade_R_head | 2.48 | 1205 | 2.48 | 252 | 0.35 |
| unicrown t=1.55 R=100 (drawing) | 1232 | 22.81 | 20.75 | 0.91 | 1179 | 1.63 | 2213 | blade_L_head | 4.56 | 2213 | 4.56 | 261 | 0.36 |
| unicrown t=1.55 R=100 head=3 (drawing) | 1257 | 20.66 | 20.75 | 1.00 | 1101 | 1.52 | 830 | blade_R_head | 1.71 | 830 | 1.71 | 256 | 0.35 |
| unicrown t=1.55 R=100 head=4 (drawing) | 1281 | 19.94 | 20.75 | 1.04 | 443 | 0.61 | 566 | ring_steerer | 1.17 | 566 | 1.17 | 262 | 0.36 |
| unicrown t=1.55 R=100 head=5 (drawing) | 1303 | 19.52 | 20.75 | 1.06 | 453 | 0.63 | 555 | ring_steerer | 1.14 | 555 | 1.14 | 262 | 0.36 |
| unicrown t=1.55 R=100 head=solid (drawing) | 1398 | 18.77 | 20.75 | 1.11 | 445 | 0.61 | 535 | ring_steerer | 1.10 | 451 | 0.93 | 266 | 0.37 |

## Summary - braking

| configuration | mass (g) | axle defl. solid (mm) | beam (mm) | beam/solid | CWSR body peak (MPa) | util. | worst HAZ peak, raw (MPa) | HAZ band | HAZ util. | HAZ hot-spot peak (MPa) | hot-spot util. | bend_outer peak (MPa) | bend util. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| crowned t=1.2 | 1077 | 16.96 | 17.18 | 1.01 | 321 | 0.44 | 381 | blade_R_crown | 0.79 | 289 | 0.60 |  |  |
| crowned t=1.4 | 1142 | 15.94 | 16.26 | 1.02 | 321 | 0.44 | 335 | blade_L_crown | 0.69 | 262 | 0.54 |  |  |
| unicrown t=1.2 R=90 | 1012 | 19.24 | 17.47 | 0.91 | 1461 | 2.02 | 1351 | blade_L_head | 2.79 | 1351 | 2.79 | 355 | 0.49 |
| unicrown t=1.2 R=110 | 1020 | 18.55 | 17.36 | 0.94 | 1304 | 1.80 | 1410 | blade_L_head | 2.91 | 1410 | 2.91 | 324 | 0.45 |
| unicrown t=1.2 R=130 | 1026 | 17.71 | 17.29 | 0.98 | 1566 | 2.16 | 1215 | blade_L_head | 2.50 | 1215 | 2.50 | 308 | 0.42 |
| unicrown t=1.4 R=90 | 1071 | 17.79 | 16.60 | 0.93 | 1585 | 2.19 | 1287 | blade_R_head | 2.65 | 1287 | 2.65 | 288 | 0.40 |
| unicrown t=1.4 R=110 | 1078 | 17.21 | 16.52 | 0.96 | 1318 | 1.82 | 1402 | blade_L_head | 2.89 | 1402 | 2.89 | 268 | 0.37 |
| unicrown t=1.4 R=130 | 1084 | 15.81 | 16.47 | 1.04 | 1604 | 2.21 | 1183 | blade_R_head | 2.44 | 1183 | 2.44 | 252 | 0.35 |
| unicrown t=1.55 R=100 (drawing) | 1232 | 22.81 | 20.75 | 0.91 | 1179 | 1.63 | 2213 | blade_L_head | 4.56 | 2213 | 4.56 | 261 | 0.36 |
| unicrown t=1.55 R=100 head=3 (drawing) | 1257 | 20.66 | 20.75 | 1.00 | 1101 | 1.52 | 830 | blade_R_head | 1.71 | 830 | 1.71 | 256 | 0.35 |
| unicrown t=1.55 R=100 head=4 (drawing) | 1281 | 19.94 | 20.75 | 1.04 | 443 | 0.61 | 566 | ring_steerer | 1.17 | 566 | 1.17 | 262 | 0.36 |
| unicrown t=1.55 R=100 head=5 (drawing) | 1303 | 19.52 | 20.75 | 1.06 | 453 | 0.63 | 555 | ring_steerer | 1.14 | 555 | 1.14 | 262 | 0.36 |
| unicrown t=1.55 R=100 head=solid (drawing) | 1398 | 18.77 | 20.75 | 1.11 | 445 | 0.61 | 535 | ring_steerer | 1.10 | 451 | 0.93 | 266 | 0.37 |

## Summary - disc_brake

| configuration | mass (g) | axle defl. solid (mm) | beam (mm) | beam/solid | CWSR body peak (MPa) | util. | worst HAZ peak, raw (MPa) | HAZ band | HAZ util. | HAZ hot-spot peak (MPa) | hot-spot util. | bend_outer peak (MPa) | bend util. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| crowned t=1.2 | 1077 | 33.85 | 34.40 | 1.02 | 1303 | 1.80 | 2643 | tab_blade | 5.45 | 1571 | 3.24 |  |  |
| crowned t=1.4 | 1142 | 32.10 | 32.84 | 1.02 | 1324 | 1.83 | 2266 | tab_blade | 4.67 | 1441 | 2.97 |  |  |
| unicrown t=1.2 R=90 | 1012 | 38.83 | 35.16 | 0.91 | 5245 | 7.23 | 5974 | blade_L_head | 12.32 | 5974 | 12.32 | 1889 | 2.61 |
| unicrown t=1.2 R=110 | 1020 | 37.33 | 34.95 | 0.94 | 4747 | 6.55 | 6220 | blade_L_head | 12.82 | 6220 | 12.82 | 1742 | 2.40 |
| unicrown t=1.2 R=130 | 1026 | 35.65 | 34.81 | 0.98 | 7342 | 10.13 | 5369 | blade_L_head | 11.07 | 5369 | 11.07 | 1634 | 2.25 |
| unicrown t=1.4 R=90 | 1071 | 36.19 | 33.69 | 0.93 | 6096 | 8.41 | 5650 | blade_L_head | 11.65 | 5650 | 11.65 | 1540 | 2.12 |
| unicrown t=1.4 R=110 | 1078 | 34.93 | 33.55 | 0.96 | 4810 | 6.63 | 6169 | blade_L_head | 12.72 | 6169 | 12.72 | 1424 | 1.96 |
| unicrown t=1.4 R=130 | 1084 | 33.48 | 33.47 | 1.00 | 7348 | 10.14 | 5256 | blade_L_head | 10.84 | 5256 | 10.84 | 1357 | 1.87 |
| unicrown t=1.55 R=100 (drawing) | 1232 | 48.39 | 43.34 | 0.90 | 4388 | 6.05 | 7461 | blade_L_head | 15.38 | 7461 | 15.38 | 1404 | 1.94 |
| unicrown t=1.55 R=100 head=3 (drawing) | 1257 | 42.98 | 43.34 | 1.01 | 4260 | 5.88 | 3661 | blade_L_head | 7.55 | 3661 | 7.55 | 1399 | 1.93 |
| unicrown t=1.55 R=100 head=4 (drawing) | 1281 | 41.29 | 43.34 | 1.05 | 2153 | 2.97 | 3226 | blade_L_head | 6.65 | 3226 | 6.65 | 1427 | 1.97 |
| unicrown t=1.55 R=100 head=5 (drawing) | 1303 | 40.31 | 43.34 | 1.08 | 1423 | 1.96 | 2006 | tab_blade | 4.14 | 1378 | 2.84 | 1423 | 1.96 |
| unicrown t=1.55 R=100 head=solid (drawing) | 1398 | 38.63 | 43.34 | 1.12 | 1458 | 2.01 | 1998 | tab_blade | 4.12 | 1290 | 2.66 | 1458 | 2.01 |

## Mesh

| configuration | tets (quadratic) | nodes | mean edge (mm) | min SICN | tets crossed by a radial line through the blade wall (median / min / max) |
|---|---|---|---|---|---|
| crowned t=1.2 | 121320 | 217119 | 2.62 | 0.083 | 3 / 1 / 4 |
| crowned t=1.4 | 122084 | 217670 | 2.65 | 0.106 | 3 / 2 / 4 |
| unicrown t=1.2 R=90 | 184859 | 330564 | 2.20 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.2 R=110 | 188134 | 335076 | 2.20 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.2 R=130 | 190185 | 338050 | 2.19 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.4 R=90 | 191279 | 346037 | 2.24 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.4 R=110 | 187501 | 333941 | 2.22 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.4 R=130 | 190268 | 338005 | 2.21 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.55 R=100 (drawing) | 180852 | 325647 | 2.37 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.55 R=100 head=3 (drawing) | 191153 | 338682 | 2.32 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.55 R=100 head=4 (drawing) | 181735 | 322463 | 2.40 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.55 R=100 head=5 (drawing) | 201995 | 351142 | 2.32 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.55 R=100 head=solid (drawing) | 186275 | 316161 | 2.50 | 0.001 | 3 / 2 / 4 |

## Stress plots (von Mises, colour scale 0 - 725 MPa; left whole fork, right crown close-up)


### static_bending

**crowned t=1.2**

![crowned_w1.2 static_bending](figures/crowned_w1.2_static_bending.png)

**crowned t=1.4**

![crowned_w1.4 static_bending](figures/crowned_w1.4_static_bending.png)

**unicrown t=1.2 R=90**

![unicrown_w1.2_R90 static_bending](figures/unicrown_w1.2_R90_static_bending.png)

**unicrown t=1.2 R=110**

![unicrown_w1.2_R110 static_bending](figures/unicrown_w1.2_R110_static_bending.png)

**unicrown t=1.2 R=130**

![unicrown_w1.2_R130 static_bending](figures/unicrown_w1.2_R130_static_bending.png)

**unicrown t=1.4 R=90**

![unicrown_w1.4_R90 static_bending](figures/unicrown_w1.4_R90_static_bending.png)

**unicrown t=1.4 R=110**

![unicrown_w1.4_R110 static_bending](figures/unicrown_w1.4_R110_static_bending.png)

**unicrown t=1.4 R=130**

![unicrown_w1.4_R130 static_bending](figures/unicrown_w1.4_R130_static_bending.png)

**unicrown t=1.55 R=100 (drawing)**

![unicrown_w1.55_R100_drawing static_bending](figures/unicrown_w1.55_R100_drawing_static_bending.png)

**unicrown t=1.55 R=100 head=3 (drawing)**

![unicrown_w1.55_R100_hw3_drawing static_bending](figures/unicrown_w1.55_R100_hw3_drawing_static_bending.png)

**unicrown t=1.55 R=100 head=4 (drawing)**

![unicrown_w1.55_R100_hw4_drawing static_bending](figures/unicrown_w1.55_R100_hw4_drawing_static_bending.png)

**unicrown t=1.55 R=100 head=5 (drawing)**

![unicrown_w1.55_R100_hw5_drawing static_bending](figures/unicrown_w1.55_R100_hw5_drawing_static_bending.png)

**unicrown t=1.55 R=100 head=solid (drawing)**

![unicrown_w1.55_R100_hwsolid_drawing static_bending](figures/unicrown_w1.55_R100_hwsolid_drawing_static_bending.png)


### braking

**crowned t=1.2**

![crowned_w1.2 braking](figures/crowned_w1.2_braking.png)

**crowned t=1.4**

![crowned_w1.4 braking](figures/crowned_w1.4_braking.png)

**unicrown t=1.2 R=90**

![unicrown_w1.2_R90 braking](figures/unicrown_w1.2_R90_braking.png)

**unicrown t=1.2 R=110**

![unicrown_w1.2_R110 braking](figures/unicrown_w1.2_R110_braking.png)

**unicrown t=1.2 R=130**

![unicrown_w1.2_R130 braking](figures/unicrown_w1.2_R130_braking.png)

**unicrown t=1.4 R=90**

![unicrown_w1.4_R90 braking](figures/unicrown_w1.4_R90_braking.png)

**unicrown t=1.4 R=110**

![unicrown_w1.4_R110 braking](figures/unicrown_w1.4_R110_braking.png)

**unicrown t=1.4 R=130**

![unicrown_w1.4_R130 braking](figures/unicrown_w1.4_R130_braking.png)

**unicrown t=1.55 R=100 (drawing)**

![unicrown_w1.55_R100_drawing braking](figures/unicrown_w1.55_R100_drawing_braking.png)

**unicrown t=1.55 R=100 head=3 (drawing)**

![unicrown_w1.55_R100_hw3_drawing braking](figures/unicrown_w1.55_R100_hw3_drawing_braking.png)

**unicrown t=1.55 R=100 head=4 (drawing)**

![unicrown_w1.55_R100_hw4_drawing braking](figures/unicrown_w1.55_R100_hw4_drawing_braking.png)

**unicrown t=1.55 R=100 head=5 (drawing)**

![unicrown_w1.55_R100_hw5_drawing braking](figures/unicrown_w1.55_R100_hw5_drawing_braking.png)

**unicrown t=1.55 R=100 head=solid (drawing)**

![unicrown_w1.55_R100_hwsolid_drawing braking](figures/unicrown_w1.55_R100_hwsolid_drawing_braking.png)


### disc_brake

**crowned t=1.2**

![crowned_w1.2 disc_brake](figures/crowned_w1.2_disc_brake.png)

**crowned t=1.4**

![crowned_w1.4 disc_brake](figures/crowned_w1.4_disc_brake.png)

**unicrown t=1.2 R=90**

![unicrown_w1.2_R90 disc_brake](figures/unicrown_w1.2_R90_disc_brake.png)

**unicrown t=1.2 R=110**

![unicrown_w1.2_R110 disc_brake](figures/unicrown_w1.2_R110_disc_brake.png)

**unicrown t=1.2 R=130**

![unicrown_w1.2_R130 disc_brake](figures/unicrown_w1.2_R130_disc_brake.png)

**unicrown t=1.4 R=90**

![unicrown_w1.4_R90 disc_brake](figures/unicrown_w1.4_R90_disc_brake.png)

**unicrown t=1.4 R=110**

![unicrown_w1.4_R110 disc_brake](figures/unicrown_w1.4_R110_disc_brake.png)

**unicrown t=1.4 R=130**

![unicrown_w1.4_R130 disc_brake](figures/unicrown_w1.4_R130_disc_brake.png)

**unicrown t=1.55 R=100 (drawing)**

![unicrown_w1.55_R100_drawing disc_brake](figures/unicrown_w1.55_R100_drawing_disc_brake.png)

**unicrown t=1.55 R=100 head=3 (drawing)**

![unicrown_w1.55_R100_hw3_drawing disc_brake](figures/unicrown_w1.55_R100_hw3_drawing_disc_brake.png)

**unicrown t=1.55 R=100 head=4 (drawing)**

![unicrown_w1.55_R100_hw4_drawing disc_brake](figures/unicrown_w1.55_R100_hw4_drawing_disc_brake.png)

**unicrown t=1.55 R=100 head=5 (drawing)**

![unicrown_w1.55_R100_hw5_drawing disc_brake](figures/unicrown_w1.55_R100_hw5_drawing_disc_brake.png)

**unicrown t=1.55 R=100 head=solid (drawing)**

![unicrown_w1.55_R100_hwsolid_drawing disc_brake](figures/unicrown_w1.55_R100_hwsolid_drawing_disc_brake.png)


## Steel reference (4130, same geometry)

Same geometry in 4130 (E = 205 GPa); a real steel fork would use thinner walls, so this only shows the stiffness ratio.

| configuration | case | axle defl. (mm) | Ti axle defl. (mm) | steel/Ti | mass (g) |
|---|---|---|---|---|---|
| unicrown_w1.4_R110 | static_bending | 8.40 | 17.21 | 0.49 | 1889 |
| unicrown_w1.4_R110 | braking | 8.40 | 17.21 | 0.49 | 1889 |
| unicrown_w1.4_R110 | disc_brake | 17.05 | 34.93 | 0.49 | 1889 |

## Mesh convergence

Configuration: unicrown_w1.4_R110.  Mesh scale multiplies every element size (smaller = finer); the finest level is the largest that fits in this machine's memory with the direct solver.


**braking** - peak von Mises per region (MPa, outside the keep-out zone)

| level | scale | tets | axle defl. (mm) | body | blade_L_dropout | blade_R_dropout | ring_steerer | tab_blade | blade_L_head | blade_R_head | bend_outer | worst HAZ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1.8 | 51362 | 17.016 | 778 | 131 | 136 | 339 | 55 | 1001 | 1005 | 263 | 1005 |
| 1 | 1.5 | 71996 | 17.108 | 1050 | 154 | 154 | 346 | 55 | 1123 | 1101 | 267 | 1123 |
| 2 | 1.2 | 127757 | 17.155 | 1163 | 177 | 178 | 462 | 57 | 1220 | 1218 | 264 | 1220 |
| 3 | 1.0 | 187501 | 17.214 | 1318 | 187 | 188 | 465 | 60 | 1402 | 1374 | 268 | 1402 |

Hot-spot peak (HAZ, elements closer than `post.toe_exclude_mm` to the weld line left out): 1005, 1123, 1220, 1402 MPa; successive change +11.8%, +8.6%, +14.9%.

Change in worst-HAZ peak between successive levels: +11.8%, +8.6%, +14.9%; axle deflection change last level: +0.34%.

Per-region change, last refinement: blade_L_dropout +5.7%, blade_R_dropout +6.1%, ring_steerer +0.5%, tab_blade +4.2%, blade_L_head +14.9%, blade_R_head +12.8%

**disc_brake** - peak von Mises per region (MPa, outside the keep-out zone)

| level | scale | tets | axle defl. (mm) | body | blade_L_dropout | blade_R_dropout | ring_steerer | tab_blade | blade_L_head | blade_R_head | bend_outer | worst HAZ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1.8 | 51362 | 34.512 | 2911 | 429 | 136 | 811 | 1490 | 4457 | 801 | 1399 | 4457 |
| 1 | 1.5 | 71996 | 34.703 | 4070 | 515 | 154 | 819 | 1690 | 4966 | 1036 | 1404 | 4966 |
| 2 | 1.2 | 127757 | 34.802 | 4465 | 608 | 178 | 1209 | 1931 | 5379 | 1527 | 1416 | 5379 |
| 3 | 1.0 | 187501 | 34.934 | 4810 | 627 | 188 | 1189 | 2252 | 6169 | 1287 | 1424 | 6169 |

Hot-spot peak (HAZ, elements closer than `post.toe_exclude_mm` to the weld line left out): 4457, 4966, 5379, 6169 MPa; successive change +11.4%, +8.3%, +14.7%.

Change in worst-HAZ peak between successive levels: +11.4%, +8.3%, +14.7%; axle deflection change last level: +0.38%.

Per-region change, last refinement: blade_L_dropout +3.2%, blade_R_dropout +6.1%, ring_steerer -1.6%, tab_blade +16.6%, blade_L_head +14.7%, blade_R_head -15.7%

**Verdict (criterion: peak HAZ stress changes < 5% on the last refinement):**

- braking: raw worst-HAZ peak changed 14.9% -> FAIL; largest single-band change 14.9% -> FAIL; hot-spot HAZ peak changed 14.9% -> FAIL
- disc_brake: raw worst-HAZ peak changed 14.7% -> FAIL; largest single-band change 16.6% -> FAIL; hot-spot HAZ peak changed 14.7% -> FAIL


## Appendix - per-region peaks

Every region for every configuration and case: see `regions.csv`. Excerpt below.


**crowned t=1.2 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 61998 (7622) | 321 | 543 | 321 | 725 | 0.44 |
| haz_blade_L_dropout | 7948 (413) | 231 | 231 | 178 | 485 | 0.48 |
| haz_blade_R_dropout | 7937 (422) | 254 | 254 | 173 | 485 | 0.52 |
| haz_steerer_crown | 9502 (0) | 136 | 136 | 136 | 485 | 0.28 |
| haz_blade_L_crown | 9625 (0) | 380 | 380 | 288 | 485 | 0.78 |
| haz_blade_R_crown | 9754 (0) | 381 | 381 | 289 | 485 | 0.79 |
| haz_tab_blade | 5937 (162) | 68 | 68 | 56 | 485 | 0.14 |

**crowned t=1.2 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 61998 (7622) | 321 | 543 | 321 | 725 | 0.44 |
| haz_blade_L_dropout | 7948 (413) | 231 | 231 | 178 | 485 | 0.48 |
| haz_blade_R_dropout | 7937 (422) | 254 | 254 | 173 | 485 | 0.52 |
| haz_steerer_crown | 9502 (0) | 136 | 136 | 136 | 485 | 0.28 |
| haz_blade_L_crown | 9625 (0) | 380 | 380 | 288 | 485 | 0.78 |
| haz_blade_R_crown | 9754 (0) | 381 | 381 | 289 | 485 | 0.79 |
| haz_tab_blade | 5937 (162) | 68 | 68 | 56 | 485 | 0.14 |

**crowned t=1.2 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 61998 (7622) | 1303 | 1365 | 1303 | 725 | 1.80 |
| haz_blade_L_dropout | 7948 (413) | 822 | 822 | 292 | 485 | 1.69 |
| haz_blade_R_dropout | 7937 (422) | 254 | 254 | 173 | 485 | 0.52 |
| haz_steerer_crown | 9502 (0) | 745 | 745 | 745 | 485 | 1.54 |
| haz_blade_L_crown | 9625 (0) | 2064 | 2064 | 1571 | 485 | 4.26 |
| haz_blade_R_crown | 9754 (0) | 385 | 385 | 291 | 485 | 0.79 |
| haz_tab_blade | 5937 (162) | 2643 | 2643 | 1355 | 485 | 5.45 |

**crowned t=1.4 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 62297 (7590) | 321 | 536 | 321 | 725 | 0.44 |
| haz_blade_L_dropout | 7913 (415) | 186 | 186 | 155 | 485 | 0.38 |
| haz_blade_R_dropout | 8003 (418) | 187 | 187 | 157 | 485 | 0.39 |
| haz_steerer_crown | 9587 (0) | 135 | 135 | 135 | 485 | 0.28 |
| haz_blade_L_crown | 9971 (0) | 335 | 335 | 261 | 485 | 0.69 |
| haz_blade_R_crown | 9833 (0) | 333 | 333 | 262 | 485 | 0.69 |
| haz_tab_blade | 5896 (161) | 58 | 58 | 48 | 485 | 0.12 |

**crowned t=1.4 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 62297 (7590) | 321 | 536 | 321 | 725 | 0.44 |
| haz_blade_L_dropout | 7913 (415) | 186 | 186 | 155 | 485 | 0.38 |
| haz_blade_R_dropout | 8003 (418) | 187 | 187 | 157 | 485 | 0.39 |
| haz_steerer_crown | 9587 (0) | 135 | 135 | 135 | 485 | 0.28 |
| haz_blade_L_crown | 9971 (0) | 335 | 335 | 261 | 485 | 0.69 |
| haz_blade_R_crown | 9833 (0) | 333 | 333 | 262 | 485 | 0.69 |
| haz_tab_blade | 5896 (161) | 58 | 58 | 48 | 485 | 0.12 |

**crowned t=1.4 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 62297 (7590) | 1324 | 1375 | 1324 | 725 | 1.83 |
| haz_blade_L_dropout | 7913 (415) | 630 | 630 | 261 | 485 | 1.30 |
| haz_blade_R_dropout | 8003 (418) | 187 | 187 | 157 | 485 | 0.39 |
| haz_steerer_crown | 9587 (0) | 736 | 736 | 736 | 485 | 1.52 |
| haz_blade_L_crown | 9971 (0) | 1810 | 1810 | 1428 | 485 | 3.73 |
| haz_blade_R_crown | 9833 (0) | 337 | 337 | 265 | 485 | 0.69 |
| haz_tab_blade | 5896 (161) | 2266 | 2266 | 1441 | 485 | 4.67 |

**unicrown t=1.2 R=90 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 104939 (8125) | 1461 | 1461 | 1461 | 725 | 2.02 |
| haz_blade_L_dropout | 7963 (410) | 246 | 246 | 180 | 485 | 0.51 |
| haz_blade_R_dropout | 8006 (443) | 250 | 250 | 176 | 485 | 0.52 |
| haz_ring_steerer | 5450 (2132) | 477 | 603 | 477 | 485 | 0.98 |
| haz_tab_blade | 5960 (157) | 69 | 69 | 57 | 485 | 0.14 |
| haz_blade_L_head | 20581 (0) | 1351 | 1351 | 1351 | 485 | 2.79 |
| haz_blade_R_head | 20693 (0) | 1312 | 1312 | 1312 | 485 | 2.71 |
| bend_outer | 8000 (0) | 355 | 355 | 355 | 725 | 0.49 |

**unicrown t=1.2 R=90 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 104939 (8125) | 1461 | 1461 | 1461 | 725 | 2.02 |
| haz_blade_L_dropout | 7963 (410) | 246 | 246 | 180 | 485 | 0.51 |
| haz_blade_R_dropout | 8006 (443) | 250 | 250 | 176 | 485 | 0.52 |
| haz_ring_steerer | 5450 (2132) | 477 | 603 | 477 | 485 | 0.98 |
| haz_tab_blade | 5960 (157) | 69 | 69 | 57 | 485 | 0.14 |
| haz_blade_L_head | 20581 (0) | 1351 | 1351 | 1351 | 485 | 2.79 |
| haz_blade_R_head | 20693 (0) | 1312 | 1312 | 1312 | 485 | 2.71 |
| bend_outer | 8000 (0) | 355 | 355 | 355 | 725 | 0.49 |

**unicrown t=1.2 R=90 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 104939 (8125) | 5245 | 5245 | 5245 | 725 | 7.23 |
| haz_blade_L_dropout | 7963 (410) | 817 | 817 | 306 | 485 | 1.68 |
| haz_blade_R_dropout | 8006 (443) | 250 | 250 | 176 | 485 | 0.52 |
| haz_ring_steerer | 5450 (2132) | 1165 | 1381 | 1165 | 485 | 2.40 |
| haz_tab_blade | 5960 (157) | 2643 | 2643 | 1357 | 485 | 5.45 |
| haz_blade_L_head | 20581 (0) | 5974 | 5974 | 5974 | 485 | 12.32 |
| haz_blade_R_head | 20693 (0) | 1310 | 1310 | 1310 | 485 | 2.70 |
| bend_outer | 8000 (0) | 1889 | 1889 | 1889 | 725 | 2.61 |

**unicrown t=1.2 R=110 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 107598 (8128) | 1304 | 1304 | 1304 | 725 | 1.80 |
| haz_blade_L_dropout | 8109 (430) | 248 | 248 | 178 | 485 | 0.51 |
| haz_blade_R_dropout | 7895 (462) | 250 | 250 | 179 | 485 | 0.52 |
| haz_ring_steerer | 5488 (2134) | 465 | 630 | 465 | 485 | 0.96 |
| haz_tab_blade | 5884 (173) | 68 | 68 | 56 | 485 | 0.14 |
| haz_blade_L_head | 20908 (0) | 1410 | 1410 | 1410 | 485 | 2.91 |
| haz_blade_R_head | 20925 (0) | 1383 | 1383 | 1383 | 485 | 2.85 |
| bend_outer | 8627 (0) | 324 | 324 | 324 | 725 | 0.45 |

**unicrown t=1.2 R=110 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 107598 (8128) | 1304 | 1304 | 1304 | 725 | 1.80 |
| haz_blade_L_dropout | 8109 (430) | 248 | 248 | 178 | 485 | 0.51 |
| haz_blade_R_dropout | 7895 (462) | 250 | 250 | 179 | 485 | 0.52 |
| haz_ring_steerer | 5488 (2134) | 465 | 630 | 465 | 485 | 0.96 |
| haz_tab_blade | 5884 (173) | 68 | 68 | 56 | 485 | 0.14 |
| haz_blade_L_head | 20908 (0) | 1410 | 1410 | 1410 | 485 | 2.91 |
| haz_blade_R_head | 20925 (0) | 1383 | 1383 | 1383 | 485 | 2.85 |
| bend_outer | 8627 (0) | 324 | 324 | 324 | 725 | 0.45 |

**unicrown t=1.2 R=110 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 107598 (8128) | 4747 | 4747 | 4747 | 725 | 6.55 |
| haz_blade_L_dropout | 8109 (430) | 816 | 816 | 305 | 485 | 1.68 |
| haz_blade_R_dropout | 7895 (462) | 250 | 250 | 179 | 485 | 0.52 |
| haz_ring_steerer | 5488 (2134) | 1231 | 1408 | 1231 | 485 | 2.54 |
| haz_tab_blade | 5884 (173) | 2648 | 2648 | 1351 | 485 | 5.46 |
| haz_blade_L_head | 20908 (0) | 6220 | 6220 | 6220 | 485 | 12.82 |
| haz_blade_R_head | 20925 (0) | 1280 | 1280 | 1280 | 485 | 2.64 |
| bend_outer | 8627 (0) | 1742 | 1742 | 1742 | 725 | 2.40 |

**unicrown t=1.2 R=130 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 109639 (8192) | 1569 | 1569 | 1569 | 725 | 2.16 |
| haz_blade_L_dropout | 7971 (429) | 248 | 248 | 179 | 485 | 0.51 |
| haz_blade_R_dropout | 7992 (454) | 249 | 249 | 178 | 485 | 0.51 |
| haz_ring_steerer | 5492 (2129) | 431 | 579 | 431 | 485 | 0.89 |
| haz_tab_blade | 5917 (169) | 70 | 70 | 57 | 485 | 0.14 |
| haz_blade_L_head | 20932 (0) | 1225 | 1225 | 1225 | 485 | 2.52 |
| haz_blade_R_head | 20869 (0) | 1206 | 1206 | 1206 | 485 | 2.49 |
| bend_outer | 9189 (0) | 309 | 309 | 309 | 725 | 0.43 |

**unicrown t=1.2 R=130 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 109639 (8192) | 1566 | 1566 | 1566 | 725 | 2.16 |
| haz_blade_L_dropout | 7971 (429) | 248 | 248 | 179 | 485 | 0.51 |
| haz_blade_R_dropout | 7992 (454) | 249 | 249 | 178 | 485 | 0.51 |
| haz_ring_steerer | 5492 (2129) | 429 | 574 | 429 | 485 | 0.89 |
| haz_tab_blade | 5917 (169) | 70 | 70 | 57 | 485 | 0.14 |
| haz_blade_L_head | 20932 (0) | 1215 | 1215 | 1215 | 485 | 2.50 |
| haz_blade_R_head | 20869 (0) | 1202 | 1202 | 1202 | 485 | 2.48 |
| bend_outer | 9189 (0) | 308 | 308 | 308 | 725 | 0.42 |

**unicrown t=1.2 R=130 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 109639 (8192) | 7342 | 7342 | 7342 | 725 | 10.13 |
| haz_blade_L_dropout | 7971 (429) | 811 | 811 | 299 | 485 | 1.67 |
| haz_blade_R_dropout | 7992 (454) | 249 | 249 | 178 | 485 | 0.51 |
| haz_ring_steerer | 5492 (2129) | 1109 | 1369 | 1109 | 485 | 2.29 |
| haz_tab_blade | 5917 (169) | 2653 | 2653 | 1351 | 485 | 5.47 |
| haz_blade_L_head | 20932 (0) | 5369 | 5369 | 5369 | 485 | 11.07 |
| haz_blade_R_head | 20869 (0) | 1045 | 1045 | 1045 | 485 | 2.15 |
| bend_outer | 9189 (0) | 1634 | 1634 | 1634 | 725 | 2.25 |

**unicrown t=1.4 R=90 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 109429 (8420) | 1585 | 1585 | 1585 | 725 | 2.19 |
| haz_blade_L_dropout | 8157 (420) | 198 | 198 | 156 | 485 | 0.41 |
| haz_blade_R_dropout | 8178 (406) | 187 | 187 | 178 | 485 | 0.38 |
| haz_ring_steerer | 5602 (2327) | 502 | 641 | 502 | 485 | 1.04 |
| haz_tab_blade | 6181 (147) | 61 | 61 | 48 | 485 | 0.12 |
| haz_blade_L_head | 21052 (0) | 1286 | 1286 | 1286 | 485 | 2.65 |
| haz_blade_R_head | 20960 (0) | 1287 | 1287 | 1287 | 485 | 2.65 |
| bend_outer | 8693 (0) | 288 | 288 | 288 | 725 | 0.40 |

**unicrown t=1.4 R=90 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 109429 (8420) | 1585 | 1585 | 1585 | 725 | 2.19 |
| haz_blade_L_dropout | 8157 (420) | 198 | 198 | 156 | 485 | 0.41 |
| haz_blade_R_dropout | 8178 (406) | 187 | 187 | 178 | 485 | 0.38 |
| haz_ring_steerer | 5602 (2327) | 502 | 641 | 502 | 485 | 1.04 |
| haz_tab_blade | 6181 (147) | 61 | 61 | 48 | 485 | 0.12 |
| haz_blade_L_head | 21052 (0) | 1286 | 1286 | 1286 | 485 | 2.65 |
| haz_blade_R_head | 20960 (0) | 1287 | 1287 | 1287 | 485 | 2.65 |
| bend_outer | 8693 (0) | 288 | 288 | 288 | 725 | 0.40 |

**unicrown t=1.4 R=90 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 109429 (8420) | 6096 | 6096 | 6096 | 725 | 8.41 |
| haz_blade_L_dropout | 8157 (420) | 608 | 608 | 229 | 485 | 1.25 |
| haz_blade_R_dropout | 8178 (406) | 187 | 187 | 178 | 485 | 0.38 |
| haz_ring_steerer | 5602 (2327) | 1214 | 1560 | 1214 | 485 | 2.50 |
| haz_tab_blade | 6181 (147) | 2063 | 2063 | 1283 | 485 | 4.25 |
| haz_blade_L_head | 21052 (0) | 5650 | 5650 | 5650 | 485 | 11.65 |
| haz_blade_R_head | 20960 (0) | 1621 | 1621 | 1621 | 485 | 3.34 |
| bend_outer | 8693 (0) | 1540 | 1540 | 1540 | 725 | 2.12 |

**unicrown t=1.4 R=110 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 107287 (8209) | 1318 | 1318 | 1318 | 725 | 1.82 |
| haz_blade_L_dropout | 7918 (427) | 187 | 187 | 151 | 485 | 0.39 |
| haz_blade_R_dropout | 7998 (448) | 188 | 188 | 155 | 485 | 0.39 |
| haz_ring_steerer | 5432 (2124) | 465 | 585 | 465 | 485 | 0.96 |
| haz_tab_blade | 5825 (169) | 60 | 60 | 48 | 485 | 0.12 |
| haz_blade_L_head | 20824 (0) | 1402 | 1402 | 1402 | 485 | 2.89 |
| haz_blade_R_head | 20840 (0) | 1374 | 1374 | 1374 | 485 | 2.83 |
| bend_outer | 8682 (0) | 268 | 268 | 268 | 725 | 0.37 |

**unicrown t=1.4 R=110 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 107287 (8209) | 1318 | 1318 | 1318 | 725 | 1.82 |
| haz_blade_L_dropout | 7918 (427) | 187 | 187 | 151 | 485 | 0.39 |
| haz_blade_R_dropout | 7998 (448) | 188 | 188 | 155 | 485 | 0.39 |
| haz_ring_steerer | 5432 (2124) | 465 | 585 | 465 | 485 | 0.96 |
| haz_tab_blade | 5825 (169) | 60 | 60 | 48 | 485 | 0.12 |
| haz_blade_L_head | 20824 (0) | 1402 | 1402 | 1402 | 485 | 2.89 |
| haz_blade_R_head | 20840 (0) | 1374 | 1374 | 1374 | 485 | 2.83 |
| bend_outer | 8682 (0) | 268 | 268 | 268 | 725 | 0.37 |

**unicrown t=1.4 R=110 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 107287 (8209) | 4810 | 4810 | 4810 | 725 | 6.63 |
| haz_blade_L_dropout | 7918 (427) | 627 | 627 | 255 | 485 | 1.29 |
| haz_blade_R_dropout | 7998 (448) | 188 | 188 | 155 | 485 | 0.39 |
| haz_ring_steerer | 5432 (2124) | 1189 | 1394 | 1189 | 485 | 2.45 |
| haz_tab_blade | 5825 (169) | 2252 | 2252 | 1424 | 485 | 4.64 |
| haz_blade_L_head | 20824 (0) | 6169 | 6169 | 6169 | 485 | 12.72 |
| haz_blade_R_head | 20840 (0) | 1287 | 1287 | 1287 | 485 | 2.65 |
| bend_outer | 8682 (0) | 1424 | 1424 | 1424 | 725 | 1.96 |

**unicrown t=1.4 R=130 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 110017 (8172) | 1587 | 1587 | 1587 | 725 | 2.19 |
| haz_blade_L_dropout | 7907 (449) | 187 | 187 | 152 | 485 | 0.39 |
| haz_blade_R_dropout | 7975 (448) | 188 | 188 | 156 | 485 | 0.39 |
| haz_ring_steerer | 5491 (2134) | 451 | 608 | 451 | 485 | 0.93 |
| haz_tab_blade | 5874 (174) | 59 | 59 | 49 | 485 | 0.12 |
| haz_blade_L_head | 20828 (0) | 1200 | 1200 | 1200 | 485 | 2.47 |
| haz_blade_R_head | 20799 (0) | 1205 | 1205 | 1205 | 485 | 2.48 |
| bend_outer | 9402 (0) | 252 | 252 | 252 | 725 | 0.35 |

**unicrown t=1.4 R=130 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 110017 (8172) | 1604 | 1604 | 1604 | 725 | 2.21 |
| haz_blade_L_dropout | 7907 (449) | 187 | 187 | 152 | 485 | 0.39 |
| haz_blade_R_dropout | 7975 (448) | 188 | 188 | 156 | 485 | 0.39 |
| haz_ring_steerer | 5491 (2134) | 418 | 595 | 418 | 485 | 0.86 |
| haz_tab_blade | 5874 (174) | 59 | 59 | 49 | 485 | 0.12 |
| haz_blade_L_head | 20828 (0) | 1053 | 1053 | 1053 | 485 | 2.17 |
| haz_blade_R_head | 20799 (0) | 1183 | 1183 | 1183 | 485 | 2.44 |
| bend_outer | 9402 (0) | 252 | 252 | 252 | 725 | 0.35 |

**unicrown t=1.4 R=130 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 110017 (8172) | 7348 | 7348 | 7348 | 725 | 10.14 |
| haz_blade_L_dropout | 7907 (449) | 623 | 623 | 254 | 485 | 1.28 |
| haz_blade_R_dropout | 7975 (448) | 188 | 188 | 156 | 485 | 0.39 |
| haz_ring_steerer | 5491 (2134) | 1138 | 1321 | 1138 | 485 | 2.35 |
| haz_tab_blade | 5874 (174) | 2292 | 2292 | 1430 | 485 | 4.72 |
| haz_blade_L_head | 20828 (0) | 5256 | 5256 | 5256 | 485 | 10.84 |
| haz_blade_R_head | 20799 (0) | 1047 | 1047 | 1047 | 485 | 2.16 |
| bend_outer | 9402 (0) | 1357 | 1357 | 1357 | 725 | 1.87 |

**unicrown t=1.55 R=100 (drawing) - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 99877 (11773) | 1179 | 1179 | 1179 | 725 | 1.63 |
| haz_blade_L_dropout | 11510 (925) | 17 | 17 | 17 | 485 | 0.04 |
| haz_blade_R_dropout | 11682 (924) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 3254 (2215) | 623 | 889 | 623 | 485 | 1.28 |
| haz_tab_blade | 5947 (170) | 50 | 50 | 43 | 485 | 0.10 |
| haz_blade_L_head | 16246 (0) | 2213 | 2213 | 2213 | 485 | 4.56 |
| haz_blade_R_head | 16329 (0) | 2211 | 2211 | 2211 | 485 | 4.56 |
| bend_outer | 11142 (0) | 261 | 261 | 261 | 725 | 0.36 |

**unicrown t=1.55 R=100 (drawing) - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 99877 (11773) | 1179 | 1179 | 1179 | 725 | 1.63 |
| haz_blade_L_dropout | 11510 (925) | 17 | 17 | 17 | 485 | 0.04 |
| haz_blade_R_dropout | 11682 (924) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 3254 (2215) | 623 | 889 | 623 | 485 | 1.28 |
| haz_tab_blade | 5947 (170) | 50 | 50 | 43 | 485 | 0.10 |
| haz_blade_L_head | 16246 (0) | 2213 | 2213 | 2213 | 485 | 4.56 |
| haz_blade_R_head | 16329 (0) | 2211 | 2211 | 2211 | 485 | 4.56 |
| bend_outer | 11142 (0) | 261 | 261 | 261 | 725 | 0.36 |

**unicrown t=1.55 R=100 (drawing) - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 99877 (11773) | 4388 | 4388 | 4388 | 725 | 6.05 |
| haz_blade_L_dropout | 11510 (925) | 111 | 111 | 96 | 485 | 0.23 |
| haz_blade_R_dropout | 11682 (924) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 3254 (2215) | 1504 | 2189 | 1504 | 485 | 3.10 |
| haz_tab_blade | 5947 (170) | 2010 | 2010 | 1264 | 485 | 4.14 |
| haz_blade_L_head | 16246 (0) | 7461 | 7461 | 7461 | 485 | 15.38 |
| haz_blade_R_head | 16329 (0) | 3982 | 3982 | 3982 | 485 | 8.21 |
| bend_outer | 11142 (0) | 1404 | 1404 | 1404 | 725 | 1.94 |

**unicrown t=1.55 R=100 head=3 (drawing) - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 105751 (11762) | 1101 | 1101 | 1101 | 725 | 1.52 |
| haz_blade_L_dropout | 11509 (925) | 17 | 17 | 17 | 485 | 0.04 |
| haz_blade_R_dropout | 11613 (912) | 15 | 15 | 15 | 485 | 0.03 |
| haz_ring_steerer | 3254 (2215) | 596 | 876 | 596 | 485 | 1.23 |
| haz_tab_blade | 5936 (166) | 50 | 50 | 43 | 485 | 0.10 |
| haz_blade_L_head | 18561 (0) | 828 | 828 | 828 | 485 | 1.71 |
| haz_blade_R_head | 18549 (0) | 830 | 830 | 830 | 485 | 1.71 |
| bend_outer | 11142 (0) | 256 | 256 | 256 | 725 | 0.35 |

**unicrown t=1.55 R=100 head=3 (drawing) - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 105751 (11762) | 1101 | 1101 | 1101 | 725 | 1.52 |
| haz_blade_L_dropout | 11509 (925) | 17 | 17 | 17 | 485 | 0.04 |
| haz_blade_R_dropout | 11613 (912) | 15 | 15 | 15 | 485 | 0.03 |
| haz_ring_steerer | 3254 (2215) | 596 | 876 | 596 | 485 | 1.23 |
| haz_tab_blade | 5936 (166) | 50 | 50 | 43 | 485 | 0.10 |
| haz_blade_L_head | 18561 (0) | 828 | 828 | 828 | 485 | 1.71 |
| haz_blade_R_head | 18549 (0) | 830 | 830 | 830 | 485 | 1.71 |
| bend_outer | 11142 (0) | 256 | 256 | 256 | 725 | 0.35 |

**unicrown t=1.55 R=100 head=3 (drawing) - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 105751 (11762) | 4260 | 4260 | 4260 | 725 | 5.88 |
| haz_blade_L_dropout | 11509 (925) | 111 | 111 | 96 | 485 | 0.23 |
| haz_blade_R_dropout | 11613 (912) | 15 | 15 | 15 | 485 | 0.03 |
| haz_ring_steerer | 3254 (2215) | 1475 | 2136 | 1475 | 485 | 3.04 |
| haz_tab_blade | 5936 (166) | 1993 | 1993 | 1255 | 485 | 4.11 |
| haz_blade_L_head | 18561 (0) | 3661 | 3661 | 3661 | 485 | 7.55 |
| haz_blade_R_head | 18549 (0) | 1243 | 1243 | 1243 | 485 | 2.56 |
| bend_outer | 11142 (0) | 1399 | 1399 | 1399 | 725 | 1.93 |

**unicrown t=1.55 R=100 head=4 (drawing) - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 101111 (11722) | 443 | 770 | 443 | 725 | 0.61 |
| haz_blade_L_dropout | 11510 (925) | 17 | 17 | 17 | 485 | 0.04 |
| haz_blade_R_dropout | 11620 (920) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 3043 (2115) | 566 | 877 | 566 | 485 | 1.17 |
| haz_tab_blade | 5920 (170) | 50 | 50 | 43 | 485 | 0.10 |
| haz_blade_L_head | 16375 (0) | 544 | 544 | 544 | 485 | 1.12 |
| haz_blade_R_head | 16304 (0) | 556 | 556 | 556 | 485 | 1.15 |
| bend_outer | 10970 (0) | 262 | 262 | 262 | 725 | 0.36 |

**unicrown t=1.55 R=100 head=4 (drawing) - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 101111 (11722) | 443 | 770 | 443 | 725 | 0.61 |
| haz_blade_L_dropout | 11510 (925) | 17 | 17 | 17 | 485 | 0.04 |
| haz_blade_R_dropout | 11620 (920) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 3043 (2115) | 566 | 877 | 566 | 485 | 1.17 |
| haz_tab_blade | 5920 (170) | 50 | 50 | 43 | 485 | 0.10 |
| haz_blade_L_head | 16375 (0) | 544 | 544 | 544 | 485 | 1.12 |
| haz_blade_R_head | 16304 (0) | 556 | 556 | 556 | 485 | 1.15 |
| bend_outer | 10970 (0) | 262 | 262 | 262 | 725 | 0.36 |

**unicrown t=1.55 R=100 head=4 (drawing) - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 101111 (11722) | 2153 | 2153 | 2153 | 725 | 2.97 |
| haz_blade_L_dropout | 11510 (925) | 111 | 111 | 96 | 485 | 0.23 |
| haz_blade_R_dropout | 11620 (920) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 3043 (2115) | 1407 | 2062 | 1407 | 485 | 2.90 |
| haz_tab_blade | 5920 (170) | 2003 | 2003 | 1254 | 485 | 4.13 |
| haz_blade_L_head | 16375 (0) | 3226 | 3226 | 3226 | 485 | 6.65 |
| haz_blade_R_head | 16304 (0) | 859 | 859 | 859 | 485 | 1.77 |
| bend_outer | 10970 (0) | 1427 | 1427 | 1427 | 725 | 1.97 |

**unicrown t=1.55 R=100 head=5 (drawing) - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 111513 (11769) | 453 | 781 | 453 | 725 | 0.63 |
| haz_blade_L_dropout | 11510 (925) | 17 | 17 | 17 | 485 | 0.04 |
| haz_blade_R_dropout | 11660 (922) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 3252 (2215) | 555 | 872 | 555 | 485 | 1.14 |
| haz_tab_blade | 5923 (168) | 49 | 49 | 43 | 485 | 0.10 |
| haz_blade_L_head | 21073 (0) | 251 | 251 | 251 | 485 | 0.52 |
| haz_blade_R_head | 21065 (0) | 262 | 262 | 262 | 485 | 0.54 |
| bend_outer | 11142 (0) | 262 | 262 | 262 | 725 | 0.36 |

**unicrown t=1.55 R=100 head=5 (drawing) - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 111513 (11769) | 453 | 781 | 453 | 725 | 0.63 |
| haz_blade_L_dropout | 11510 (925) | 17 | 17 | 17 | 485 | 0.04 |
| haz_blade_R_dropout | 11660 (922) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 3252 (2215) | 555 | 872 | 555 | 485 | 1.14 |
| haz_tab_blade | 5923 (168) | 49 | 49 | 43 | 485 | 0.10 |
| haz_blade_L_head | 21073 (0) | 251 | 251 | 251 | 485 | 0.52 |
| haz_blade_R_head | 21065 (0) | 262 | 262 | 262 | 485 | 0.54 |
| bend_outer | 11142 (0) | 262 | 262 | 262 | 725 | 0.36 |

**unicrown t=1.55 R=100 head=5 (drawing) - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 111513 (11769) | 1423 | 1878 | 1423 | 725 | 1.96 |
| haz_blade_L_dropout | 11510 (925) | 111 | 111 | 96 | 485 | 0.23 |
| haz_blade_R_dropout | 11660 (922) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 3252 (2215) | 1378 | 2101 | 1378 | 485 | 2.84 |
| haz_tab_blade | 5923 (168) | 2006 | 2006 | 1267 | 485 | 4.14 |
| haz_blade_L_head | 21073 (0) | 1273 | 1273 | 1273 | 485 | 2.62 |
| haz_blade_R_head | 21065 (0) | 530 | 530 | 530 | 485 | 1.09 |
| bend_outer | 11142 (0) | 1423 | 1423 | 1423 | 725 | 1.96 |

**unicrown t=1.55 R=100 head=solid (drawing) - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 96596 (11825) | 445 | 781 | 445 | 725 | 0.61 |
| haz_blade_L_dropout | 11430 (923) | 17 | 17 | 17 | 485 | 0.04 |
| haz_blade_R_dropout | 11602 (921) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 2865 (2138) | 535 | 910 | 451 | 485 | 1.10 |
| haz_tab_blade | 5928 (172) | 50 | 50 | 43 | 485 | 0.10 |
| haz_blade_L_head | 20749 (0) | 251 | 251 | 251 | 485 | 0.52 |
| haz_blade_R_head | 21126 (0) | 251 | 251 | 251 | 485 | 0.52 |
| bend_outer | 10975 (0) | 266 | 266 | 266 | 725 | 0.37 |

**unicrown t=1.55 R=100 head=solid (drawing) - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 96596 (11825) | 445 | 781 | 445 | 725 | 0.61 |
| haz_blade_L_dropout | 11430 (923) | 17 | 17 | 17 | 485 | 0.04 |
| haz_blade_R_dropout | 11602 (921) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 2865 (2138) | 535 | 910 | 451 | 485 | 1.10 |
| haz_tab_blade | 5928 (172) | 50 | 50 | 43 | 485 | 0.10 |
| haz_blade_L_head | 20749 (0) | 251 | 251 | 251 | 485 | 0.52 |
| haz_blade_R_head | 21126 (0) | 251 | 251 | 251 | 485 | 0.52 |
| bend_outer | 10975 (0) | 266 | 266 | 266 | 725 | 0.37 |

**unicrown t=1.55 R=100 head=solid (drawing) - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 96596 (11825) | 1458 | 1911 | 1458 | 725 | 2.01 |
| haz_blade_L_dropout | 11430 (923) | 111 | 111 | 97 | 485 | 0.23 |
| haz_blade_R_dropout | 11602 (921) | 14 | 14 | 14 | 485 | 0.03 |
| haz_ring_steerer | 2865 (2138) | 1292 | 2149 | 1161 | 485 | 2.66 |
| haz_tab_blade | 5928 (172) | 1998 | 1998 | 1282 | 485 | 4.12 |
| haz_blade_L_head | 20749 (0) | 1290 | 1290 | 1290 | 485 | 2.66 |
| haz_blade_R_head | 21126 (0) | 246 | 246 | 246 | 485 | 0.51 |
| bend_outer | 10975 (0) | 1458 | 1458 | 1458 | 725 | 2.01 |
