Configuration: unicrown_w1.4_R110.  Mesh scale multiplies every element size (smaller = finer); the finest level is the largest that fits in this machine's memory with the direct solver.


**braking** - peak von Mises per region (MPa, outside the keep-out zone)

| level | scale | tets | axle defl. (mm) | body | blade_L_dropout | blade_R_dropout | ring_steerer | tab_blade | blade_L_head | blade_R_head | bend_outer | worst HAZ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1.5 | 69960 | 17.093 | 1026 | 126 | 130 | 346 | 51 | 1146 | 1123 | 267 | 1146 |
| 1 | 1.3 | 84405 | 17.140 | 1027 | 119 | 122 | 342 | 54 | 1147 | 1169 | 268 | 1169 |
| 2 | 1.15 | 138548 | 17.191 | 1263 | 118 | 122 | 470 | 56 | 1409 | 1402 | 270 | 1409 |
| 3 | 1.0 | 180283 | 17.202 | 1287 | 136 | 139 | 465 | 55 | 1429 | 1400 | 268 | 1429 |

Hot-spot peak (HAZ, elements closer than `post.toe_exclude_mm` to the weld line left out): 1146, 1169, 1409, 1429 MPa; successive change +2.1%, +20.5%, +1.4%.

Change in worst-HAZ peak between successive levels: +2.1%, +20.5%, +1.4%; axle deflection change last level: +0.07%.

Per-region change, last refinement: blade_L_dropout +14.8%, blade_R_dropout +13.6%, ring_steerer -1.1%, tab_blade -2.3%, blade_L_head +1.4%, blade_R_head -0.1%

**disc_brake** - peak von Mises per region (MPa, outside the keep-out zone)

| level | scale | tets | axle defl. (mm) | body | blade_L_dropout | blade_R_dropout | ring_steerer | tab_blade | blade_L_head | blade_R_head | bend_outer | worst HAZ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1.5 | 69960 | 35.665 | 2078 | 1285 | 130 | 651 | 1820 | 2914 | 1560 | 815 | 2914 |
| 1 | 1.3 | 84405 | 35.755 | 2078 | 1213 | 122 | 648 | 1938 | 2918 | 1626 | 813 | 2918 |
| 2 | 1.15 | 138548 | 35.852 | 2661 | 1250 | 122 | 915 | 2137 | 3576 | 1957 | 828 | 3576 |
| 3 | 1.0 | 180283 | 35.875 | 2622 | 1375 | 139 | 907 | 2378 | 3626 | 1958 | 819 | 3626 |

Hot-spot peak (HAZ, elements closer than `post.toe_exclude_mm` to the weld line left out): 2914, 2918, 3576, 3626 MPa; successive change +0.1%, +22.6%, +1.4%.

Change in worst-HAZ peak between successive levels: +0.1%, +22.6%, +1.4%; axle deflection change last level: +0.06%.

Per-region change, last refinement: blade_L_dropout +10.0%, blade_R_dropout +13.6%, ring_steerer -0.9%, tab_blade +11.3%, blade_L_head +1.4%, blade_R_head +0.1%

**Verdict (criterion: peak HAZ stress changes < 5% on the last refinement):**

- braking: raw worst-HAZ peak changed 1.4% -> PASS; largest single-band change 14.8% -> FAIL; hot-spot HAZ peak changed 1.4% -> PASS
- disc_brake: raw worst-HAZ peak changed 1.4% -> PASS; largest single-band change 13.6% -> FAIL; hot-spot HAZ peak changed 1.4% -> PASS
