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
