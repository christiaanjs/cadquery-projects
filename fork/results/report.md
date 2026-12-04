# Titanium fork - variant comparison report

> **Loads are PLACEHOLDERS.** The forces in `fork/loads.yaml` are round numbers, not the values of ISO 4210-6 (see README). Absolute stresses and utilisations scale with them; use the tables to *compare variants*, not to judge compliance.

Linear elastic, welds modelled as bonded material, no residual stress, no fatigue assessment. Utilisation = peak von Mises / yield of the region's material (725 MPa CWSR, 485 MPa annealed HAZ). Peaks are integration-point values (not extrapolated) and exclude a keep-out zone around constraints and load introduction (`post.exclude_mm`); `regions.csv` also carries the raw peaks. The bonded weld toe is a stress singularity, so the *raw* HAZ peak keeps growing with mesh refinement (see Mesh convergence); the *hot-spot* peak additionally leaves out elements closer than `post.toe_exclude_mm` to the weld line.

Load cases: static_bending 1000 N (placeholder), braking 1000 N (placeholder), disc_brake: tyre braking force 1000 N (placeholder).


## Summary - static_bending

| configuration | mass (g) | axle defl. solid (mm) | beam (mm) | beam/solid | CWSR body peak (MPa) | util. | worst HAZ peak, raw (MPa) | HAZ band | HAZ util. | HAZ hot-spot peak (MPa) | hot-spot util. | bend_outer peak (MPa) | bend util. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| crowned t=1.2 | 1017 | 15.97 | 16.67 | 1.04 | 374 | 0.52 | 372 | blade_L_crown | 0.77 | 287 | 0.59 |  |  |
| crowned t=1.4 | 1081 | 15.03 | 15.79 | 1.05 | 372 | 0.51 | 323 | blade_R_crown | 0.67 | 256 | 0.53 |  |  |
| unicrown t=1.2 R=90 | 959 | 16.37 | 16.39 | 1.00 | 360 | 0.50 | 426 | blade_R_plate | 0.88 | 277 | 0.57 | 357 | 0.49 |
| unicrown t=1.2 R=110 | 973 | 15.78 | 16.20 | 1.03 | 322 | 0.44 | 418 | blade_R_plate | 0.86 | 270 | 0.56 | 322 | 0.44 |
| unicrown t=1.2 R=130 | 986 | 15.37 | 16.05 | 1.04 | 304 | 0.42 | 509 | blade_L_plate | 1.05 | 322 | 0.66 | 304 | 0.42 |
| unicrown t=1.4 R=90 | 1017 | 15.02 | 15.59 | 1.04 | 297 | 0.41 | 426 | blade_R_plate | 0.88 | 277 | 0.57 | 295 | 0.41 |
| unicrown t=1.4 R=110 | 1029 | 14.57 | 15.44 | 1.06 | 291 | 0.40 | 419 | blade_R_plate | 0.86 | 277 | 0.57 | 269 | 0.37 |
| unicrown t=1.4 R=130 | 1041 | 14.26 | 15.32 | 1.07 | 292 | 0.40 | 509 | blade_L_plate | 1.05 | 328 | 0.68 | 252 | 0.35 |

## Summary - braking

| configuration | mass (g) | axle defl. solid (mm) | beam (mm) | beam/solid | CWSR body peak (MPa) | util. | worst HAZ peak, raw (MPa) | HAZ band | HAZ util. | HAZ hot-spot peak (MPa) | hot-spot util. | bend_outer peak (MPa) | bend util. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| crowned t=1.2 | 1017 | 15.97 | 16.67 | 1.04 | 374 | 0.52 | 372 | blade_L_crown | 0.77 | 287 | 0.59 |  |  |
| crowned t=1.4 | 1081 | 15.03 | 15.79 | 1.05 | 372 | 0.51 | 323 | blade_R_crown | 0.67 | 256 | 0.53 |  |  |
| unicrown t=1.2 R=90 | 959 | 16.37 | 16.39 | 1.00 | 360 | 0.50 | 426 | blade_R_plate | 0.88 | 277 | 0.57 | 357 | 0.49 |
| unicrown t=1.2 R=110 | 973 | 15.78 | 16.20 | 1.03 | 322 | 0.44 | 418 | blade_R_plate | 0.86 | 270 | 0.56 | 322 | 0.44 |
| unicrown t=1.2 R=130 | 986 | 15.37 | 16.05 | 1.04 | 304 | 0.42 | 509 | blade_L_plate | 1.05 | 322 | 0.66 | 304 | 0.42 |
| unicrown t=1.4 R=90 | 1017 | 15.02 | 15.59 | 1.04 | 297 | 0.41 | 426 | blade_R_plate | 0.88 | 277 | 0.57 | 295 | 0.41 |
| unicrown t=1.4 R=110 | 1029 | 14.57 | 15.44 | 1.06 | 291 | 0.40 | 419 | blade_R_plate | 0.86 | 277 | 0.57 | 269 | 0.37 |
| unicrown t=1.4 R=130 | 1041 | 14.26 | 15.32 | 1.07 | 292 | 0.40 | 509 | blade_L_plate | 1.05 | 328 | 0.68 | 252 | 0.35 |

## Summary - disc_brake

| configuration | mass (g) | axle defl. solid (mm) | beam (mm) | beam/solid | CWSR body peak (MPa) | util. | worst HAZ peak, raw (MPa) | HAZ band | HAZ util. | HAZ hot-spot peak (MPa) | hot-spot util. | bend_outer peak (MPa) | bend util. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| crowned t=1.2 | 1017 | 30.39 | 31.93 | 1.05 | 1187 | 1.64 | 2482 | tab_blade | 5.12 | 1459 | 3.01 |  |  |
| crowned t=1.4 | 1081 | 28.86 | 30.51 | 1.06 | 1078 | 1.49 | 2128 | tab_blade | 4.39 | 1385 | 2.86 |  |  |
| unicrown t=1.2 R=90 | 959 | 30.98 | 31.44 | 1.01 | 1836 | 2.53 | 2489 | tab_blade | 5.13 | 1439 | 2.97 | 1814 | 2.50 |
| unicrown t=1.2 R=110 | 973 | 29.81 | 31.06 | 1.04 | 1650 | 2.28 | 2483 | tab_blade | 5.12 | 1367 | 2.82 | 1650 | 2.28 |
| unicrown t=1.2 R=130 | 986 | 28.99 | 30.78 | 1.06 | 1543 | 2.13 | 2517 | tab_blade | 5.19 | 1400 | 2.89 | 1543 | 2.13 |
| unicrown t=1.4 R=90 | 1017 | 28.69 | 30.18 | 1.05 | 1546 | 2.13 | 2156 | tab_blade | 4.45 | 1400 | 2.89 | 1506 | 2.08 |
| unicrown t=1.4 R=110 | 1029 | 27.78 | 29.88 | 1.08 | 1368 | 1.89 | 2149 | tab_blade | 4.43 | 1370 | 2.83 | 1367 | 1.88 |
| unicrown t=1.4 R=130 | 1041 | 27.17 | 29.67 | 1.09 | 1288 | 1.78 | 2172 | tab_blade | 4.48 | 1391 | 2.87 | 1272 | 1.75 |

## Mesh

| configuration | tets (quadratic) | nodes | mean edge (mm) | min SICN | tets crossed by a radial line through the blade wall (median / min / max) |
|---|---|---|---|---|---|
| crowned t=1.2 | 154319 | 270787 | 2.39 | 0.039 | 3 / 2 / 5 |
| crowned t=1.4 | 154606 | 270719 | 2.42 | 0.099 | 3 / 2 / 4 |
| unicrown t=1.2 R=90 | 184709 | 323367 | 2.20 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.2 R=110 | 190522 | 333050 | 2.20 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.2 R=130 | 195498 | 341337 | 2.18 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.4 R=90 | 184622 | 323158 | 2.23 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.4 R=110 | 190151 | 332112 | 2.22 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.4 R=130 | 194779 | 340261 | 2.21 | 0.001 | 3 / 2 / 5 |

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


## Steel reference (4130, same geometry)

Same geometry in 4130 (E = 205 GPa); a real steel fork would use thinner walls, so this only shows the stiffness ratio.

| configuration | case | axle defl. (mm) | Ti axle defl. (mm) | steel/Ti | mass (g) |
|---|---|---|---|---|---|
| unicrown_w1.4_R110 | static_bending | 7.11 | 14.57 | 0.49 | 1804 |
| unicrown_w1.4_R110 | braking | 7.11 | 14.57 | 0.49 | 1804 |
| unicrown_w1.4_R110 | disc_brake | 13.56 | 27.78 | 0.49 | 1804 |

## Mesh convergence

Configuration: unicrown_w1.4_R110.  Mesh scale multiplies every element size (smaller = finer); the finest level is the largest that fits in this machine's memory with the direct solver.


**braking** - peak von Mises per region (MPa, outside the keep-out zone)

| level | scale | tets | axle defl. (mm) | body | blade_L_dropout | blade_R_dropout | ring_steerer | blade_L_plate | blade_R_plate | tab_blade | blade_L_steerer | ring_blade_L | blade_R_steerer | ring_blade_R | bend_outer | worst HAZ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1.8 | 47765 | 14.505 | 289 | 134 | 132 | 387 | 320 | 330 | 55 | 192 | 287 | 191 | 298 | 262 | 387 |
| 1 | 1.4 | 84799 | 14.554 | 291 | 173 | 180 | 386 | 361 | 375 | 58 | 194 | 330 | 192 | 332 | 261 | 386 |
| 2 | 1.0 | 190151 | 14.569 | 291 | 201 | 204 | 399 | 409 | 419 | 57 | 209 | 389 | 207 | 400 | 269 | 419 |

Hot-spot peak (HAZ, elements closer than `post.toe_exclude_mm` to the weld line left out): 220, 264, 277 MPa; successive change +20.1%, +4.8%.

Change in worst-HAZ peak between successive levels: -0.4%, +8.6%; axle deflection change last level: +0.10%.

Per-region change, last refinement: blade_L_dropout +16.5%, blade_R_dropout +13.0%, ring_steerer +3.5%, blade_L_plate +13.4%, blade_R_plate +11.8%, tab_blade -1.0%, blade_L_steerer +7.5%, ring_blade_L +17.6%, blade_R_steerer +8.2%, ring_blade_R +20.5%

**disc_brake** - peak von Mises per region (MPa, outside the keep-out zone)

| level | scale | tets | axle defl. (mm) | body | blade_L_dropout | blade_R_dropout | ring_steerer | blade_L_plate | blade_R_plate | tab_blade | blade_L_steerer | ring_blade_L | blade_R_steerer | ring_blade_R | bend_outer | worst HAZ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1.8 | 47765 | 27.639 | 1363 | 371 | 132 | 959 | 989 | 545 | 1555 | 1506 | 1130 | 783 | 458 | 1363 | 1555 |
| 1 | 1.4 | 84799 | 27.748 | 1350 | 425 | 180 | 883 | 1144 | 599 | 1698 | 1585 | 1279 | 800 | 532 | 1350 | 1698 |
| 2 | 1.0 | 190151 | 27.779 | 1368 | 491 | 204 | 1009 | 1477 | 658 | 2149 | 1675 | 1495 | 754 | 629 | 1367 | 2149 |

Hot-spot peak (HAZ, elements closer than `post.toe_exclude_mm` to the weld line left out): 959, 1083, 1370 MPa; successive change +13.0%, +26.5%.

Change in worst-HAZ peak between successive levels: +9.2%, +26.5%; axle deflection change last level: +0.11%.

Per-region change, last refinement: blade_L_dropout +15.5%, blade_R_dropout +13.0%, ring_steerer +14.3%, blade_L_plate +29.1%, blade_R_plate +9.9%, tab_blade +26.5%, blade_L_steerer +5.7%, ring_blade_L +16.9%, blade_R_steerer -5.8%, ring_blade_R +18.3%

**Verdict (criterion: peak HAZ stress changes < 5% on the last refinement):**

- braking: raw worst-HAZ peak changed 8.6% -> FAIL; largest single-band change 20.5% -> FAIL; hot-spot HAZ peak changed 4.8% -> PASS
- disc_brake: raw worst-HAZ peak changed 26.5% -> FAIL; largest single-band change 29.1% -> FAIL; hot-spot HAZ peak changed 26.5% -> FAIL


## Appendix - per-region peaks

Every region for every configuration and case: see `regions.csv`. Excerpt below.


**crowned t=1.2 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 91379 (13159) | 374 | 544 | 374 | 725 | 0.52 |
| haz_blade_L_dropout | 6548 (352) | 241 | 241 | 228 | 485 | 0.50 |
| haz_blade_R_dropout | 6463 (330) | 253 | 253 | 238 | 485 | 0.52 |
| haz_steerer_crown | 9871 (0) | 126 | 126 | 126 | 485 | 0.26 |
| haz_blade_L_crown | 10028 (0) | 372 | 372 | 280 | 485 | 0.77 |
| haz_blade_R_crown | 9969 (0) | 367 | 367 | 287 | 485 | 0.76 |
| haz_tab_blade | 6040 (180) | 68 | 68 | 56 | 485 | 0.14 |

**crowned t=1.2 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 91379 (13159) | 374 | 544 | 374 | 725 | 0.52 |
| haz_blade_L_dropout | 6548 (352) | 241 | 241 | 228 | 485 | 0.50 |
| haz_blade_R_dropout | 6463 (330) | 253 | 253 | 238 | 485 | 0.52 |
| haz_steerer_crown | 9871 (0) | 126 | 126 | 126 | 485 | 0.26 |
| haz_blade_L_crown | 10028 (0) | 372 | 372 | 280 | 485 | 0.77 |
| haz_blade_R_crown | 9969 (0) | 367 | 367 | 287 | 485 | 0.76 |
| haz_tab_blade | 6040 (180) | 68 | 68 | 56 | 485 | 0.14 |

**crowned t=1.2 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 91379 (13159) | 1187 | 1345 | 1187 | 725 | 1.64 |
| haz_blade_L_dropout | 6548 (352) | 652 | 652 | 442 | 485 | 1.34 |
| haz_blade_R_dropout | 6463 (330) | 253 | 253 | 238 | 485 | 0.52 |
| haz_steerer_crown | 9871 (0) | 673 | 673 | 673 | 485 | 1.39 |
| haz_blade_L_crown | 10028 (0) | 1958 | 1958 | 1459 | 485 | 4.04 |
| haz_blade_R_crown | 9969 (0) | 371 | 371 | 289 | 485 | 0.76 |
| haz_tab_blade | 6040 (180) | 2482 | 2482 | 1321 | 485 | 5.12 |

**crowned t=1.4 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 91488 (13187) | 372 | 552 | 372 | 725 | 0.51 |
| haz_blade_L_dropout | 6501 (339) | 196 | 196 | 192 | 485 | 0.40 |
| haz_blade_R_dropout | 6451 (327) | 204 | 204 | 202 | 485 | 0.42 |
| haz_steerer_crown | 9737 (0) | 124 | 124 | 124 | 485 | 0.26 |
| haz_blade_L_crown | 10187 (0) | 315 | 315 | 256 | 485 | 0.65 |
| haz_blade_R_crown | 10219 (0) | 323 | 323 | 255 | 485 | 0.67 |
| haz_tab_blade | 5988 (182) | 58 | 58 | 48 | 485 | 0.12 |

**crowned t=1.4 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 91488 (13187) | 372 | 552 | 372 | 725 | 0.51 |
| haz_blade_L_dropout | 6501 (339) | 196 | 196 | 192 | 485 | 0.40 |
| haz_blade_R_dropout | 6451 (327) | 204 | 204 | 202 | 485 | 0.42 |
| haz_steerer_crown | 9737 (0) | 124 | 124 | 124 | 485 | 0.26 |
| haz_blade_L_crown | 10187 (0) | 315 | 315 | 256 | 485 | 0.65 |
| haz_blade_R_crown | 10219 (0) | 323 | 323 | 255 | 485 | 0.67 |
| haz_tab_blade | 5988 (182) | 58 | 58 | 48 | 485 | 0.12 |

**crowned t=1.4 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 91488 (13187) | 1078 | 1358 | 1078 | 725 | 1.49 |
| haz_blade_L_dropout | 6501 (339) | 493 | 493 | 360 | 485 | 1.02 |
| haz_blade_R_dropout | 6451 (327) | 204 | 204 | 202 | 485 | 0.42 |
| haz_steerer_crown | 9737 (0) | 664 | 664 | 664 | 485 | 1.37 |
| haz_blade_L_crown | 10187 (0) | 1643 | 1643 | 1346 | 485 | 3.39 |
| haz_blade_R_crown | 10219 (0) | 326 | 326 | 258 | 485 | 0.67 |
| haz_tab_blade | 5988 (182) | 2128 | 2128 | 1385 | 485 | 4.39 |

**unicrown t=1.2 R=90 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 116507 (14973) | 360 | 579 | 360 | 725 | 0.50 |
| haz_blade_L_dropout | 6421 (348) | 254 | 254 | 243 | 485 | 0.52 |
| haz_blade_R_dropout | 6485 (324) | 258 | 258 | 244 | 485 | 0.53 |
| haz_ring_steerer | 5829 (2036) | 388 | 620 | 277 | 485 | 0.80 |
| haz_blade_L_plate | 3310 (0) | 399 | 399 | 236 | 485 | 0.82 |
| haz_blade_R_plate | 3329 (0) | 426 | 426 | 215 | 485 | 0.88 |
| haz_tab_blade | 5991 (194) | 66 | 66 | 57 | 485 | 0.14 |
| haz_blade_L_steerer | 4103 (0) | 182 | 182 | 114 | 485 | 0.38 |
| haz_ring_blade_L | 5474 (0) | 337 | 337 | 161 | 485 | 0.69 |
| haz_blade_R_steerer | 4020 (0) | 185 | 185 | 111 | 485 | 0.38 |
| haz_ring_blade_R | 5365 (0) | 339 | 339 | 219 | 485 | 0.70 |
| bend_outer | 16201 (0) | 357 | 357 | 357 | 725 | 0.49 |

**unicrown t=1.2 R=90 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 116507 (14973) | 360 | 579 | 360 | 725 | 0.50 |
| haz_blade_L_dropout | 6421 (348) | 254 | 254 | 243 | 485 | 0.52 |
| haz_blade_R_dropout | 6485 (324) | 258 | 258 | 244 | 485 | 0.53 |
| haz_ring_steerer | 5829 (2036) | 388 | 620 | 277 | 485 | 0.80 |
| haz_blade_L_plate | 3310 (0) | 399 | 399 | 236 | 485 | 0.82 |
| haz_blade_R_plate | 3329 (0) | 426 | 426 | 215 | 485 | 0.88 |
| haz_tab_blade | 5991 (194) | 66 | 66 | 57 | 485 | 0.14 |
| haz_blade_L_steerer | 4103 (0) | 182 | 182 | 114 | 485 | 0.38 |
| haz_ring_blade_L | 5474 (0) | 337 | 337 | 161 | 485 | 0.69 |
| haz_blade_R_steerer | 4020 (0) | 185 | 185 | 111 | 485 | 0.38 |
| haz_ring_blade_R | 5365 (0) | 339 | 339 | 219 | 485 | 0.70 |
| bend_outer | 16201 (0) | 357 | 357 | 357 | 725 | 0.49 |

**unicrown t=1.2 R=90 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 116507 (14973) | 1836 | 1836 | 1836 | 725 | 2.53 |
| haz_blade_L_dropout | 6421 (348) | 614 | 614 | 474 | 485 | 1.27 |
| haz_blade_R_dropout | 6485 (324) | 258 | 258 | 244 | 485 | 0.53 |
| haz_ring_steerer | 5829 (2036) | 1016 | 1379 | 675 | 485 | 2.09 |
| haz_blade_L_plate | 3310 (0) | 1348 | 1348 | 757 | 485 | 2.78 |
| haz_blade_R_plate | 3329 (0) | 673 | 673 | 673 | 485 | 1.39 |
| haz_tab_blade | 5991 (194) | 2489 | 2489 | 1439 | 485 | 5.13 |
| haz_blade_L_steerer | 4103 (0) | 1448 | 1448 | 729 | 485 | 2.99 |
| haz_ring_blade_L | 5474 (0) | 1416 | 1416 | 664 | 485 | 2.92 |
| haz_blade_R_steerer | 4020 (0) | 662 | 662 | 605 | 485 | 1.36 |
| haz_ring_blade_R | 5365 (0) | 587 | 587 | 488 | 485 | 1.21 |
| bend_outer | 16201 (0) | 1814 | 1814 | 1814 | 725 | 2.50 |

**unicrown t=1.2 R=110 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 121231 (15023) | 322 | 594 | 322 | 725 | 0.44 |
| haz_blade_L_dropout | 6476 (326) | 251 | 251 | 235 | 485 | 0.52 |
| haz_blade_R_dropout | 6497 (327) | 254 | 254 | 237 | 485 | 0.52 |
| haz_ring_steerer | 6048 (2029) | 399 | 544 | 268 | 485 | 0.82 |
| haz_blade_L_plate | 3686 (0) | 411 | 411 | 263 | 485 | 0.85 |
| haz_blade_R_plate | 3758 (0) | 418 | 418 | 270 | 485 | 0.86 |
| haz_tab_blade | 5958 (199) | 69 | 69 | 56 | 485 | 0.14 |
| haz_blade_L_steerer | 4186 (0) | 207 | 207 | 108 | 485 | 0.43 |
| haz_ring_blade_L | 5270 (0) | 405 | 405 | 222 | 485 | 0.84 |
| haz_blade_R_steerer | 4227 (0) | 195 | 195 | 109 | 485 | 0.40 |
| haz_ring_blade_R | 5281 (0) | 399 | 399 | 235 | 485 | 0.82 |
| bend_outer | 17256 (0) | 322 | 322 | 322 | 725 | 0.44 |

**unicrown t=1.2 R=110 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 121231 (15023) | 322 | 594 | 322 | 725 | 0.44 |
| haz_blade_L_dropout | 6476 (326) | 251 | 251 | 235 | 485 | 0.52 |
| haz_blade_R_dropout | 6497 (327) | 254 | 254 | 237 | 485 | 0.52 |
| haz_ring_steerer | 6048 (2029) | 399 | 544 | 268 | 485 | 0.82 |
| haz_blade_L_plate | 3686 (0) | 411 | 411 | 263 | 485 | 0.85 |
| haz_blade_R_plate | 3758 (0) | 418 | 418 | 270 | 485 | 0.86 |
| haz_tab_blade | 5958 (199) | 69 | 69 | 56 | 485 | 0.14 |
| haz_blade_L_steerer | 4186 (0) | 207 | 207 | 108 | 485 | 0.43 |
| haz_ring_blade_L | 5270 (0) | 405 | 405 | 222 | 485 | 0.84 |
| haz_blade_R_steerer | 4227 (0) | 195 | 195 | 109 | 485 | 0.40 |
| haz_ring_blade_R | 5281 (0) | 399 | 399 | 235 | 485 | 0.82 |
| bend_outer | 17256 (0) | 322 | 322 | 322 | 725 | 0.44 |

**unicrown t=1.2 R=110 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 121231 (15023) | 1650 | 1650 | 1650 | 725 | 2.28 |
| haz_blade_L_dropout | 6476 (326) | 613 | 613 | 457 | 485 | 1.26 |
| haz_blade_R_dropout | 6497 (327) | 254 | 254 | 237 | 485 | 0.52 |
| haz_ring_steerer | 6048 (2029) | 1009 | 1215 | 661 | 485 | 2.08 |
| haz_blade_L_plate | 3686 (0) | 1493 | 1493 | 791 | 485 | 3.08 |
| haz_blade_R_plate | 3758 (0) | 658 | 658 | 658 | 485 | 1.36 |
| haz_tab_blade | 5958 (199) | 2483 | 2483 | 1367 | 485 | 5.12 |
| haz_blade_L_steerer | 4186 (0) | 1667 | 1667 | 760 | 485 | 3.44 |
| haz_ring_blade_L | 5270 (0) | 1559 | 1559 | 827 | 485 | 3.22 |
| haz_blade_R_steerer | 4227 (0) | 756 | 756 | 631 | 485 | 1.56 |
| haz_ring_blade_R | 5281 (0) | 629 | 629 | 502 | 485 | 1.30 |
| bend_outer | 17256 (0) | 1650 | 1650 | 1650 | 725 | 2.28 |

**unicrown t=1.2 R=130 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 126123 (14937) | 304 | 590 | 304 | 725 | 0.42 |
| haz_blade_L_dropout | 6451 (355) | 256 | 256 | 245 | 485 | 0.53 |
| haz_blade_R_dropout | 6401 (346) | 259 | 259 | 242 | 485 | 0.53 |
| haz_ring_steerer | 6249 (2037) | 404 | 635 | 269 | 485 | 0.83 |
| haz_blade_L_plate | 3912 (0) | 509 | 509 | 322 | 485 | 1.05 |
| haz_blade_R_plate | 3955 (0) | 504 | 504 | 315 | 485 | 1.04 |
| haz_tab_blade | 5915 (188) | 68 | 68 | 56 | 485 | 0.14 |
| haz_blade_L_steerer | 4289 (0) | 239 | 239 | 104 | 485 | 0.49 |
| haz_ring_blade_L | 5044 (0) | 443 | 443 | 257 | 485 | 0.91 |
| haz_blade_R_steerer | 4234 (0) | 215 | 215 | 112 | 485 | 0.44 |
| haz_ring_blade_R | 5062 (0) | 436 | 436 | 182 | 485 | 0.90 |
| bend_outer | 18728 (0) | 304 | 304 | 304 | 725 | 0.42 |

**unicrown t=1.2 R=130 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 126123 (14937) | 304 | 590 | 304 | 725 | 0.42 |
| haz_blade_L_dropout | 6451 (355) | 256 | 256 | 245 | 485 | 0.53 |
| haz_blade_R_dropout | 6401 (346) | 259 | 259 | 242 | 485 | 0.53 |
| haz_ring_steerer | 6249 (2037) | 404 | 635 | 269 | 485 | 0.83 |
| haz_blade_L_plate | 3912 (0) | 509 | 509 | 322 | 485 | 1.05 |
| haz_blade_R_plate | 3955 (0) | 504 | 504 | 315 | 485 | 1.04 |
| haz_tab_blade | 5915 (188) | 68 | 68 | 56 | 485 | 0.14 |
| haz_blade_L_steerer | 4289 (0) | 239 | 239 | 104 | 485 | 0.49 |
| haz_ring_blade_L | 5044 (0) | 443 | 443 | 257 | 485 | 0.91 |
| haz_blade_R_steerer | 4234 (0) | 215 | 215 | 112 | 485 | 0.44 |
| haz_ring_blade_R | 5062 (0) | 436 | 436 | 182 | 485 | 0.90 |
| bend_outer | 18728 (0) | 304 | 304 | 304 | 725 | 0.42 |

**unicrown t=1.2 R=130 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 126123 (14937) | 1543 | 1543 | 1543 | 725 | 2.13 |
| haz_blade_L_dropout | 6451 (355) | 611 | 611 | 473 | 485 | 1.26 |
| haz_blade_R_dropout | 6401 (346) | 259 | 259 | 242 | 485 | 0.53 |
| haz_ring_steerer | 6249 (2037) | 952 | 1355 | 595 | 485 | 1.96 |
| haz_blade_L_plate | 3912 (0) | 1476 | 1476 | 889 | 485 | 3.04 |
| haz_blade_R_plate | 3955 (0) | 722 | 722 | 722 | 485 | 1.49 |
| haz_tab_blade | 5915 (188) | 2517 | 2517 | 1400 | 485 | 5.19 |
| haz_blade_L_steerer | 4289 (0) | 1898 | 1898 | 791 | 485 | 3.91 |
| haz_ring_blade_L | 5044 (0) | 1526 | 1526 | 665 | 485 | 3.15 |
| haz_blade_R_steerer | 4234 (0) | 825 | 825 | 655 | 485 | 1.70 |
| haz_ring_blade_R | 5062 (0) | 670 | 670 | 351 | 485 | 1.38 |
| bend_outer | 18728 (0) | 1543 | 1543 | 1543 | 725 | 2.13 |

**unicrown t=1.4 R=90 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 116556 (15038) | 297 | 579 | 297 | 725 | 0.41 |
| haz_blade_L_dropout | 6317 (347) | 201 | 201 | 198 | 485 | 0.41 |
| haz_blade_R_dropout | 6451 (340) | 205 | 205 | 201 | 485 | 0.42 |
| haz_ring_steerer | 5829 (2036) | 388 | 620 | 277 | 485 | 0.80 |
| haz_blade_L_plate | 3306 (0) | 399 | 399 | 236 | 485 | 0.82 |
| haz_blade_R_plate | 3312 (0) | 426 | 426 | 215 | 485 | 0.88 |
| haz_tab_blade | 5877 (191) | 56 | 56 | 48 | 485 | 0.12 |
| haz_blade_L_steerer | 4117 (0) | 183 | 183 | 110 | 485 | 0.38 |
| haz_ring_blade_L | 5447 (0) | 337 | 337 | 161 | 485 | 0.69 |
| haz_blade_R_steerer | 4044 (0) | 187 | 187 | 107 | 485 | 0.39 |
| haz_ring_blade_R | 5414 (0) | 339 | 339 | 219 | 485 | 0.70 |
| bend_outer | 16315 (0) | 295 | 295 | 295 | 725 | 0.41 |

**unicrown t=1.4 R=90 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 116556 (15038) | 297 | 579 | 297 | 725 | 0.41 |
| haz_blade_L_dropout | 6317 (347) | 201 | 201 | 198 | 485 | 0.41 |
| haz_blade_R_dropout | 6451 (340) | 205 | 205 | 201 | 485 | 0.42 |
| haz_ring_steerer | 5829 (2036) | 388 | 620 | 277 | 485 | 0.80 |
| haz_blade_L_plate | 3306 (0) | 399 | 399 | 236 | 485 | 0.82 |
| haz_blade_R_plate | 3312 (0) | 426 | 426 | 215 | 485 | 0.88 |
| haz_tab_blade | 5877 (191) | 56 | 56 | 48 | 485 | 0.12 |
| haz_blade_L_steerer | 4117 (0) | 183 | 183 | 110 | 485 | 0.38 |
| haz_ring_blade_L | 5447 (0) | 337 | 337 | 161 | 485 | 0.69 |
| haz_blade_R_steerer | 4044 (0) | 187 | 187 | 107 | 485 | 0.39 |
| haz_ring_blade_R | 5414 (0) | 339 | 339 | 219 | 485 | 0.70 |
| bend_outer | 16315 (0) | 295 | 295 | 295 | 725 | 0.41 |

**unicrown t=1.4 R=90 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 116556 (15038) | 1546 | 1546 | 1546 | 725 | 2.13 |
| haz_blade_L_dropout | 6317 (347) | 494 | 494 | 364 | 485 | 1.02 |
| haz_blade_R_dropout | 6451 (340) | 205 | 205 | 201 | 485 | 0.42 |
| haz_ring_steerer | 5829 (2036) | 1015 | 1379 | 675 | 485 | 2.09 |
| haz_blade_L_plate | 3306 (0) | 1347 | 1347 | 757 | 485 | 2.78 |
| haz_blade_R_plate | 3312 (0) | 673 | 673 | 673 | 485 | 1.39 |
| haz_tab_blade | 5877 (191) | 2156 | 2156 | 1400 | 485 | 4.45 |
| haz_blade_L_steerer | 4117 (0) | 1455 | 1455 | 733 | 485 | 3.00 |
| haz_ring_blade_L | 5447 (0) | 1415 | 1415 | 664 | 485 | 2.92 |
| haz_blade_R_steerer | 4044 (0) | 669 | 669 | 606 | 485 | 1.38 |
| haz_ring_blade_R | 5414 (0) | 587 | 587 | 488 | 485 | 1.21 |
| bend_outer | 16315 (0) | 1506 | 1506 | 1506 | 725 | 2.08 |

**unicrown t=1.4 R=110 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 121577 (14888) | 291 | 594 | 291 | 725 | 0.40 |
| haz_blade_L_dropout | 6314 (328) | 201 | 201 | 198 | 485 | 0.41 |
| haz_blade_R_dropout | 6443 (334) | 204 | 204 | 201 | 485 | 0.42 |
| haz_ring_steerer | 6057 (2029) | 399 | 544 | 268 | 485 | 0.82 |
| haz_blade_L_plate | 3689 (0) | 409 | 409 | 277 | 485 | 0.84 |
| haz_blade_R_plate | 3695 (0) | 419 | 419 | 272 | 485 | 0.86 |
| haz_tab_blade | 5841 (204) | 57 | 57 | 48 | 485 | 0.12 |
| haz_blade_L_steerer | 4152 (0) | 209 | 209 | 109 | 485 | 0.43 |
| haz_ring_blade_L | 5243 (0) | 389 | 389 | 222 | 485 | 0.80 |
| haz_blade_R_steerer | 4122 (0) | 207 | 207 | 97 | 485 | 0.43 |
| haz_ring_blade_R | 5235 (0) | 400 | 400 | 188 | 485 | 0.83 |
| bend_outer | 17336 (0) | 269 | 269 | 269 | 725 | 0.37 |

**unicrown t=1.4 R=110 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 121577 (14888) | 291 | 594 | 291 | 725 | 0.40 |
| haz_blade_L_dropout | 6314 (328) | 201 | 201 | 198 | 485 | 0.41 |
| haz_blade_R_dropout | 6443 (334) | 204 | 204 | 201 | 485 | 0.42 |
| haz_ring_steerer | 6057 (2029) | 399 | 544 | 268 | 485 | 0.82 |
| haz_blade_L_plate | 3689 (0) | 409 | 409 | 277 | 485 | 0.84 |
| haz_blade_R_plate | 3695 (0) | 419 | 419 | 272 | 485 | 0.86 |
| haz_tab_blade | 5841 (204) | 57 | 57 | 48 | 485 | 0.12 |
| haz_blade_L_steerer | 4152 (0) | 209 | 209 | 109 | 485 | 0.43 |
| haz_ring_blade_L | 5243 (0) | 389 | 389 | 222 | 485 | 0.80 |
| haz_blade_R_steerer | 4122 (0) | 207 | 207 | 97 | 485 | 0.43 |
| haz_ring_blade_R | 5235 (0) | 400 | 400 | 188 | 485 | 0.83 |
| bend_outer | 17336 (0) | 269 | 269 | 269 | 725 | 0.37 |

**unicrown t=1.4 R=110 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 121577 (14888) | 1368 | 1368 | 1368 | 725 | 1.89 |
| haz_blade_L_dropout | 6314 (328) | 491 | 491 | 352 | 485 | 1.01 |
| haz_blade_R_dropout | 6443 (334) | 204 | 204 | 201 | 485 | 0.42 |
| haz_ring_steerer | 6057 (2029) | 1009 | 1215 | 661 | 485 | 2.08 |
| haz_blade_L_plate | 3689 (0) | 1477 | 1477 | 790 | 485 | 3.05 |
| haz_blade_R_plate | 3695 (0) | 658 | 658 | 658 | 485 | 1.36 |
| haz_tab_blade | 5841 (204) | 2149 | 2149 | 1370 | 485 | 4.43 |
| haz_blade_L_steerer | 4152 (0) | 1675 | 1675 | 763 | 485 | 3.45 |
| haz_ring_blade_L | 5243 (0) | 1495 | 1495 | 822 | 485 | 3.08 |
| haz_blade_R_steerer | 4122 (0) | 754 | 754 | 630 | 485 | 1.55 |
| haz_ring_blade_R | 5235 (0) | 629 | 629 | 449 | 485 | 1.30 |
| bend_outer | 17336 (0) | 1367 | 1367 | 1367 | 725 | 1.88 |

**unicrown t=1.4 R=130 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 125451 (14893) | 292 | 590 | 292 | 725 | 0.40 |
| haz_blade_L_dropout | 6418 (333) | 203 | 203 | 200 | 485 | 0.42 |
| haz_blade_R_dropout | 6387 (338) | 199 | 199 | 193 | 485 | 0.41 |
| haz_ring_steerer | 6249 (2037) | 404 | 635 | 269 | 485 | 0.83 |
| haz_blade_L_plate | 3927 (0) | 509 | 509 | 328 | 485 | 1.05 |
| haz_blade_R_plate | 3970 (0) | 508 | 508 | 326 | 485 | 1.05 |
| haz_tab_blade | 5912 (188) | 58 | 58 | 48 | 485 | 0.12 |
| haz_blade_L_steerer | 4263 (0) | 239 | 239 | 104 | 485 | 0.49 |
| haz_ring_blade_L | 5047 (0) | 443 | 443 | 259 | 485 | 0.91 |
| haz_blade_R_steerer | 4338 (0) | 217 | 217 | 111 | 485 | 0.45 |
| haz_ring_blade_R | 5028 (0) | 437 | 437 | 263 | 485 | 0.90 |
| bend_outer | 18860 (0) | 252 | 252 | 252 | 725 | 0.35 |

**unicrown t=1.4 R=130 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 125451 (14893) | 292 | 590 | 292 | 725 | 0.40 |
| haz_blade_L_dropout | 6418 (333) | 203 | 203 | 200 | 485 | 0.42 |
| haz_blade_R_dropout | 6387 (338) | 199 | 199 | 193 | 485 | 0.41 |
| haz_ring_steerer | 6249 (2037) | 404 | 635 | 269 | 485 | 0.83 |
| haz_blade_L_plate | 3927 (0) | 509 | 509 | 328 | 485 | 1.05 |
| haz_blade_R_plate | 3970 (0) | 508 | 508 | 326 | 485 | 1.05 |
| haz_tab_blade | 5912 (188) | 58 | 58 | 48 | 485 | 0.12 |
| haz_blade_L_steerer | 4263 (0) | 239 | 239 | 104 | 485 | 0.49 |
| haz_ring_blade_L | 5047 (0) | 443 | 443 | 259 | 485 | 0.91 |
| haz_blade_R_steerer | 4338 (0) | 217 | 217 | 111 | 485 | 0.45 |
| haz_ring_blade_R | 5028 (0) | 437 | 437 | 263 | 485 | 0.90 |
| bend_outer | 18860 (0) | 252 | 252 | 252 | 725 | 0.35 |

**unicrown t=1.4 R=130 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 125451 (14893) | 1288 | 1336 | 1288 | 725 | 1.78 |
| haz_blade_L_dropout | 6418 (333) | 490 | 490 | 367 | 485 | 1.01 |
| haz_blade_R_dropout | 6387 (338) | 199 | 199 | 193 | 485 | 0.41 |
| haz_ring_steerer | 6249 (2037) | 952 | 1355 | 595 | 485 | 1.96 |
| haz_blade_L_plate | 3927 (0) | 1476 | 1476 | 889 | 485 | 3.04 |
| haz_blade_R_plate | 3970 (0) | 758 | 758 | 758 | 485 | 1.56 |
| haz_tab_blade | 5912 (188) | 2172 | 2172 | 1391 | 485 | 4.48 |
| haz_blade_L_steerer | 4263 (0) | 1906 | 1906 | 793 | 485 | 3.93 |
| haz_ring_blade_L | 5047 (0) | 1526 | 1526 | 668 | 485 | 3.15 |
| haz_blade_R_steerer | 4338 (0) | 824 | 824 | 653 | 485 | 1.70 |
| haz_ring_blade_R | 5028 (0) | 673 | 673 | 576 | 485 | 1.39 |
| bend_outer | 18860 (0) | 1272 | 1272 | 1272 | 725 | 1.75 |
