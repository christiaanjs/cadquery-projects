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
