# Titanium fork - variant comparison report

> **Loads are user-supplied and UNVERIFIED against ISO 4210-6.** The forces in `fork/loads.yaml` come from TBIS 4210-6:2025 as supplied by the project owner; they have not been checked against a licensed copy of ISO 4210-6:2023. Bicycle class used: **city_trekking**. Pass/fail criteria (ISO 4210-2 cl. 4.9) are not applied. Use the tables to *compare variants*, not to judge compliance.

Linear elastic, welds modelled as bonded material, no residual stress, no fatigue assessment. Utilisation = peak von Mises / yield of the region's material (725 MPa CWSR, 485 MPa annealed HAZ). Peaks are integration-point values (not extrapolated) and exclude a keep-out zone around constraints and load introduction (`post.exclude_mm`); `regions.csv` also carries the raw peaks. The bonded weld toe is a stress singularity, so the *raw* HAZ peak keeps growing with mesh refinement (see Mesh convergence); the *hot-spot* peak additionally leaves out elements closer than `post.toe_exclude_mm` to the weld line.

Load cases (city_trekking): static_bending 1000 N, braking 1000 N (assumed equal to static bending), disc_brake: 1000 N rearward on the torque arm.


## Summary - static_bending

| configuration | mass (g) | axle defl. solid (mm) | beam (mm) | beam/solid | CWSR body peak (MPa) | util. | worst HAZ peak, raw (MPa) | HAZ band | HAZ util. | HAZ hot-spot peak (MPa) | hot-spot util. | bend_outer peak (MPa) | bend util. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| crowned t=1.2 | 957 | 16.94 | 17.18 | 1.01 | 320 | 0.44 | 390 | blade_R_crown | 0.80 | 291 | 0.60 |  |  |
| crowned t=1.4 | 1023 | 15.93 | 16.26 | 1.02 | 319 | 0.44 | 336 | blade_L_crown | 0.69 | 260 | 0.54 |  |  |
| unicrown t=1.2 R=90 | 892 | 19.22 | 17.47 | 0.91 | 1439 | 1.98 | 1372 | blade_L_head | 2.83 | 1372 | 2.83 | 354 | 0.49 |
| unicrown t=1.2 R=110 | 899 | 18.54 | 17.36 | 0.94 | 1273 | 1.76 | 1437 | blade_L_head | 2.96 | 1437 | 2.96 | 322 | 0.44 |
| unicrown t=1.2 R=130 | 906 | 17.76 | 17.29 | 0.97 | 1780 | 2.46 | 1353 | blade_L_head | 2.79 | 1353 | 2.79 | 304 | 0.42 |
| unicrown t=1.4 R=90 | 953 | 17.74 | 16.60 | 0.94 | 1376 | 1.90 | 1151 | blade_L_head | 2.37 | 1151 | 2.37 | 291 | 0.40 |
| unicrown t=1.4 R=110 | 960 | 17.20 | 16.52 | 0.96 | 1287 | 1.77 | 1429 | blade_L_head | 2.95 | 1429 | 2.95 | 268 | 0.37 |
| unicrown t=1.4 R=130 | 966 | 16.52 | 16.47 | 1.00 | 1816 | 2.50 | 1386 | blade_R_head | 2.86 | 1386 | 2.86 | 260 | 0.36 |
| unicrown t=1.55 R=100 (drawing) | 979 | 22.80 | 20.75 | 0.91 | 1109 | 1.53 | 2485 | blade_L_head | 5.12 | 2485 | 5.12 | 256 | 0.35 |
| unicrown t=1.55 R=100 head=3 (drawing) | 1004 | 20.66 | 20.75 | 1.00 | 1031 | 1.42 | 944 | blade_R_head | 1.95 | 944 | 1.95 | 256 | 0.35 |
| unicrown t=1.55 R=100 head=4 (drawing) | 1028 | 19.97 | 20.75 | 1.04 | 565 | 0.78 | 604 | blade_L_head | 1.25 | 604 | 1.25 | 259 | 0.36 |
| unicrown t=1.55 R=100 head=5 (drawing) | 1050 | 19.55 | 20.75 | 1.06 | 463 | 0.64 | 538 | ring_steerer | 1.11 | 538 | 1.11 | 262 | 0.36 |
| unicrown t=1.55 R=100 head=solid (drawing) | 1145 | 18.78 | 20.75 | 1.10 | 448 | 0.62 | 547 | ring_steerer | 1.13 | 435 | 0.90 | 268 | 0.37 |

## Summary - braking

| configuration | mass (g) | axle defl. solid (mm) | beam (mm) | beam/solid | CWSR body peak (MPa) | util. | worst HAZ peak, raw (MPa) | HAZ band | HAZ util. | HAZ hot-spot peak (MPa) | hot-spot util. | bend_outer peak (MPa) | bend util. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| crowned t=1.2 | 957 | 16.94 | 17.18 | 1.01 | 320 | 0.44 | 390 | blade_R_crown | 0.80 | 291 | 0.60 |  |  |
| crowned t=1.4 | 1023 | 15.93 | 16.26 | 1.02 | 319 | 0.44 | 336 | blade_L_crown | 0.69 | 260 | 0.54 |  |  |
| unicrown t=1.2 R=90 | 892 | 19.22 | 17.47 | 0.91 | 1439 | 1.98 | 1372 | blade_L_head | 2.83 | 1372 | 2.83 | 354 | 0.49 |
| unicrown t=1.2 R=110 | 899 | 18.54 | 17.36 | 0.94 | 1273 | 1.76 | 1437 | blade_L_head | 2.96 | 1437 | 2.96 | 322 | 0.44 |
| unicrown t=1.2 R=130 | 906 | 17.76 | 17.29 | 0.97 | 1780 | 2.46 | 1353 | blade_L_head | 2.79 | 1353 | 2.79 | 304 | 0.42 |
| unicrown t=1.4 R=90 | 953 | 17.74 | 16.60 | 0.94 | 1376 | 1.90 | 1151 | blade_L_head | 2.37 | 1151 | 2.37 | 291 | 0.40 |
| unicrown t=1.4 R=110 | 960 | 17.20 | 16.52 | 0.96 | 1287 | 1.77 | 1429 | blade_L_head | 2.95 | 1429 | 2.95 | 268 | 0.37 |
| unicrown t=1.4 R=130 | 966 | 16.52 | 16.47 | 1.00 | 1816 | 2.50 | 1386 | blade_R_head | 2.86 | 1386 | 2.86 | 260 | 0.36 |
| unicrown t=1.55 R=100 (drawing) | 979 | 22.80 | 20.75 | 0.91 | 1109 | 1.53 | 2485 | blade_L_head | 5.12 | 2485 | 5.12 | 256 | 0.35 |
| unicrown t=1.55 R=100 head=3 (drawing) | 1004 | 20.66 | 20.75 | 1.00 | 1031 | 1.42 | 944 | blade_R_head | 1.95 | 944 | 1.95 | 256 | 0.35 |
| unicrown t=1.55 R=100 head=4 (drawing) | 1028 | 19.97 | 20.75 | 1.04 | 565 | 0.78 | 604 | blade_L_head | 1.25 | 604 | 1.25 | 259 | 0.36 |
| unicrown t=1.55 R=100 head=5 (drawing) | 1050 | 19.55 | 20.75 | 1.06 | 463 | 0.64 | 538 | ring_steerer | 1.11 | 538 | 1.11 | 262 | 0.36 |
| unicrown t=1.55 R=100 head=solid (drawing) | 1145 | 18.78 | 20.75 | 1.10 | 448 | 0.62 | 547 | ring_steerer | 1.13 | 435 | 0.90 | 268 | 0.37 |

## Summary - disc_brake

| configuration | mass (g) | axle defl. solid (mm) | beam (mm) | beam/solid | CWSR body peak (MPa) | util. | worst HAZ peak, raw (MPa) | HAZ band | HAZ util. | HAZ hot-spot peak (MPa) | hot-spot util. | bend_outer peak (MPa) | bend util. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| crowned t=1.2 | 957 | 35.65 | 36.04 | 1.01 | 1251 | 1.73 | 2771 | tab_blade | 5.71 | 1748 | 3.60 |  |  |
| crowned t=1.4 | 1023 | 33.24 | 33.83 | 1.02 | 958 | 1.32 | 2409 | tab_blade | 4.97 | 1367 | 2.82 |  |  |
| unicrown t=1.2 R=90 | 892 | 40.31 | 36.63 | 0.91 | 2910 | 4.01 | 3513 | blade_L_head | 7.24 | 3513 | 7.24 | 1076 | 1.48 |
| unicrown t=1.2 R=110 | 899 | 38.98 | 36.42 | 0.93 | 2592 | 3.57 | 3657 | blade_L_head | 7.54 | 3657 | 7.54 | 992 | 1.37 |
| unicrown t=1.2 R=130 | 906 | 37.45 | 36.27 | 0.97 | 4408 | 6.08 | 3571 | blade_L_head | 7.36 | 3571 | 7.36 | 938 | 1.29 |
| unicrown t=1.4 R=90 | 953 | 36.93 | 34.50 | 0.93 | 2764 | 3.81 | 2946 | blade_L_head | 6.07 | 2946 | 6.07 | 883 | 1.22 |
| unicrown t=1.4 R=110 | 960 | 35.87 | 34.36 | 0.96 | 2622 | 3.62 | 3626 | blade_L_head | 7.48 | 3626 | 7.48 | 819 | 1.13 |
| unicrown t=1.4 R=130 | 966 | 34.54 | 34.26 | 0.99 | 4353 | 6.00 | 3523 | blade_L_head | 7.26 | 3523 | 7.26 | 804 | 1.11 |
| unicrown t=1.55 R=100 (drawing) | 979 | 46.15 | 42.02 | 0.91 | 2892 | 3.99 | 4860 | blade_L_head | 10.02 | 4860 | 10.02 | 747 | 1.03 |
| unicrown t=1.55 R=100 head=3 (drawing) | 1004 | 42.27 | 42.02 | 0.99 | 2862 | 3.95 | 2383 | blade_L_head | 4.91 | 2383 | 4.91 | 751 | 1.04 |
| unicrown t=1.55 R=100 head=4 (drawing) | 1028 | 40.97 | 42.02 | 1.03 | 1088 | 1.50 | 2245 | tab_blade | 4.63 | 1991 | 4.10 | 781 | 1.08 |
| unicrown t=1.55 R=100 head=5 (drawing) | 1050 | 40.17 | 42.02 | 1.05 | 880 | 1.21 | 2246 | tab_blade | 4.63 | 1178 | 2.43 | 785 | 1.08 |
| unicrown t=1.55 R=100 head=solid (drawing) | 1145 | 38.69 | 42.02 | 1.09 | 832 | 1.15 | 2248 | tab_blade | 4.64 | 1179 | 2.43 | 808 | 1.11 |

## Mesh

| configuration | tets (quadratic) | nodes | mean edge (mm) | min SICN | tets crossed by a radial line through the blade wall (median / min / max) |
|---|---|---|---|---|---|
| crowned t=1.2 | 113311 | 207718 | 2.59 | 0.019 | 3 / 2 / 4 |
| crowned t=1.4 | 114279 | 208931 | 2.62 | 0.013 | 3 / 2 / 4 |
| unicrown t=1.2 R=90 | 176823 | 321205 | 2.17 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.2 R=110 | 179526 | 325016 | 2.16 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.2 R=130 | 163651 | 299796 | 2.27 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.4 R=90 | 154992 | 288451 | 2.35 | 0.001 | 3 / 2 / 5 |
| unicrown t=1.4 R=110 | 180283 | 325829 | 2.18 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.4 R=130 | 164589 | 300619 | 2.29 | 0.001 | 3 / 2 / 5 |
| unicrown t=1.55 R=100 (drawing) | 185657 | 340368 | 2.16 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.55 R=100 head=3 (drawing) | 200540 | 359371 | 2.10 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.55 R=100 head=4 (drawing) | 190901 | 340520 | 2.19 | 0.001 | 3 / 2 / 4 |
| unicrown t=1.55 R=100 head=5 (drawing) | 197041 | 347583 | 2.19 | 0.001 | 3 / 3 / 4 |
| unicrown t=1.55 R=100 head=solid (drawing) | 159134 | 278539 | 2.49 | 0.001 | 3 / 2 / 4 |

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
| unicrown_w1.4_R110 | static_bending | 8.40 | 17.20 | 0.49 | 1682 |
| unicrown_w1.4_R110 | braking | 8.40 | 17.20 | 0.49 | 1682 |
| unicrown_w1.4_R110 | disc_brake | 17.51 | 35.87 | 0.49 | 1682 |

## Mesh convergence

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


## Appendix - per-region peaks

Every region for every configuration and case: see `regions.csv`. Excerpt below.


**crowned t=1.2 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 60931 (4460) | 320 | 564 | 320 | 725 | 0.44 |
| haz_blade_L_dropout | 6194 (266) | 174 | 174 | 174 | 485 | 0.36 |
| haz_blade_R_dropout | 6506 (284) | 165 | 165 | 165 | 485 | 0.34 |
| haz_steerer_crown | 9455 (0) | 140 | 140 | 140 | 485 | 0.29 |
| haz_blade_L_crown | 9584 (0) | 381 | 381 | 285 | 485 | 0.79 |
| haz_blade_R_crown | 9712 (0) | 390 | 390 | 291 | 485 | 0.80 |
| haz_tab_blade | 5766 (153) | 62 | 62 | 55 | 485 | 0.13 |

**crowned t=1.2 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 60931 (4460) | 320 | 564 | 320 | 725 | 0.44 |
| haz_blade_L_dropout | 6194 (266) | 174 | 174 | 174 | 485 | 0.36 |
| haz_blade_R_dropout | 6506 (284) | 165 | 165 | 165 | 485 | 0.34 |
| haz_steerer_crown | 9455 (0) | 140 | 140 | 140 | 485 | 0.29 |
| haz_blade_L_crown | 9584 (0) | 381 | 381 | 285 | 485 | 0.79 |
| haz_blade_R_crown | 9712 (0) | 390 | 390 | 291 | 485 | 0.80 |
| haz_tab_blade | 5766 (153) | 62 | 62 | 55 | 485 | 0.13 |

**crowned t=1.2 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 60931 (4460) | 1251 | 1251 | 1251 | 725 | 1.73 |
| haz_blade_L_dropout | 6194 (266) | 1748 | 1748 | 1748 | 485 | 3.60 |
| haz_blade_R_dropout | 6506 (284) | 165 | 165 | 165 | 485 | 0.34 |
| haz_steerer_crown | 9455 (0) | 377 | 377 | 377 | 485 | 0.78 |
| haz_blade_L_crown | 9584 (0) | 1102 | 1102 | 826 | 485 | 2.27 |
| haz_blade_R_crown | 9712 (0) | 388 | 388 | 290 | 485 | 0.80 |
| haz_tab_blade | 5766 (153) | 2771 | 2771 | 1565 | 485 | 5.71 |

**crowned t=1.4 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 60766 (4419) | 319 | 564 | 319 | 725 | 0.44 |
| haz_blade_L_dropout | 6417 (289) | 135 | 135 | 135 | 485 | 0.28 |
| haz_blade_R_dropout | 6718 (293) | 127 | 127 | 127 | 485 | 0.26 |
| haz_steerer_crown | 9589 (0) | 138 | 138 | 138 | 485 | 0.28 |
| haz_blade_L_crown | 9967 (0) | 336 | 336 | 254 | 485 | 0.69 |
| haz_blade_R_crown | 9976 (0) | 327 | 327 | 260 | 485 | 0.67 |
| haz_tab_blade | 5692 (153) | 55 | 55 | 48 | 485 | 0.11 |

**crowned t=1.4 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 60766 (4419) | 319 | 564 | 319 | 725 | 0.44 |
| haz_blade_L_dropout | 6417 (289) | 135 | 135 | 135 | 485 | 0.28 |
| haz_blade_R_dropout | 6718 (293) | 127 | 127 | 127 | 485 | 0.26 |
| haz_steerer_crown | 9589 (0) | 138 | 138 | 138 | 485 | 0.28 |
| haz_blade_L_crown | 9967 (0) | 336 | 336 | 254 | 485 | 0.69 |
| haz_blade_R_crown | 9976 (0) | 327 | 327 | 260 | 485 | 0.67 |
| haz_tab_blade | 5692 (153) | 55 | 55 | 48 | 485 | 0.11 |

**crowned t=1.4 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 60766 (4419) | 958 | 1068 | 958 | 725 | 1.32 |
| haz_blade_L_dropout | 6417 (289) | 1367 | 1367 | 1367 | 485 | 2.82 |
| haz_blade_R_dropout | 6718 (293) | 127 | 127 | 127 | 485 | 0.26 |
| haz_steerer_crown | 9589 (0) | 376 | 376 | 376 | 485 | 0.77 |
| haz_blade_L_crown | 9967 (0) | 972 | 972 | 727 | 485 | 2.00 |
| haz_blade_R_crown | 9976 (0) | 326 | 326 | 259 | 485 | 0.67 |
| haz_tab_blade | 5692 (153) | 2409 | 2409 | 1345 | 485 | 4.97 |

**unicrown t=1.2 R=90 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 103787 (5012) | 1439 | 1439 | 1439 | 725 | 1.98 |
| haz_blade_L_dropout | 6244 (255) | 173 | 173 | 173 | 485 | 0.36 |
| haz_blade_R_dropout | 6450 (262) | 165 | 165 | 165 | 485 | 0.34 |
| haz_ring_steerer | 5539 (2125) | 466 | 565 | 466 | 485 | 0.96 |
| haz_tab_blade | 5688 (161) | 61 | 61 | 55 | 485 | 0.13 |
| haz_blade_L_head | 20591 (0) | 1372 | 1372 | 1372 | 485 | 2.83 |
| haz_blade_R_head | 20709 (0) | 1332 | 1332 | 1332 | 485 | 2.75 |
| bend_outer | 8001 (0) | 354 | 354 | 354 | 725 | 0.49 |

**unicrown t=1.2 R=90 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 103787 (5012) | 1439 | 1439 | 1439 | 725 | 1.98 |
| haz_blade_L_dropout | 6244 (255) | 173 | 173 | 173 | 485 | 0.36 |
| haz_blade_R_dropout | 6450 (262) | 165 | 165 | 165 | 485 | 0.34 |
| haz_ring_steerer | 5539 (2125) | 466 | 565 | 466 | 485 | 0.96 |
| haz_tab_blade | 5688 (161) | 61 | 61 | 55 | 485 | 0.13 |
| haz_blade_L_head | 20591 (0) | 1372 | 1372 | 1372 | 485 | 2.83 |
| haz_blade_R_head | 20709 (0) | 1332 | 1332 | 1332 | 485 | 2.75 |
| bend_outer | 8001 (0) | 354 | 354 | 354 | 725 | 0.49 |

**unicrown t=1.2 R=90 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 103787 (5012) | 2910 | 2910 | 2910 | 725 | 4.01 |
| haz_blade_L_dropout | 6244 (255) | 1746 | 1746 | 1746 | 485 | 3.60 |
| haz_blade_R_dropout | 6450 (262) | 165 | 165 | 165 | 485 | 0.34 |
| haz_ring_steerer | 5539 (2125) | 903 | 1037 | 903 | 485 | 1.86 |
| haz_tab_blade | 5688 (161) | 2776 | 2776 | 1597 | 485 | 5.72 |
| haz_blade_L_head | 20591 (0) | 3513 | 3513 | 3513 | 485 | 7.24 |
| haz_blade_R_head | 20709 (0) | 1800 | 1800 | 1800 | 485 | 3.71 |
| bend_outer | 8001 (0) | 1076 | 1076 | 1076 | 725 | 1.48 |

**unicrown t=1.2 R=110 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 105985 (4943) | 1273 | 1273 | 1273 | 725 | 1.76 |
| haz_blade_L_dropout | 6280 (251) | 174 | 174 | 174 | 485 | 0.36 |
| haz_blade_R_dropout | 6421 (255) | 164 | 164 | 164 | 485 | 0.34 |
| haz_ring_steerer | 5520 (2091) | 488 | 633 | 488 | 485 | 1.01 |
| haz_tab_blade | 5708 (173) | 61 | 61 | 55 | 485 | 0.13 |
| haz_blade_L_head | 20843 (0) | 1437 | 1437 | 1437 | 485 | 2.96 |
| haz_blade_R_head | 21056 (0) | 1408 | 1408 | 1408 | 485 | 2.90 |
| bend_outer | 8627 (0) | 322 | 322 | 322 | 725 | 0.44 |

**unicrown t=1.2 R=110 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 105985 (4943) | 1273 | 1273 | 1273 | 725 | 1.76 |
| haz_blade_L_dropout | 6280 (251) | 174 | 174 | 174 | 485 | 0.36 |
| haz_blade_R_dropout | 6421 (255) | 164 | 164 | 164 | 485 | 0.34 |
| haz_ring_steerer | 5520 (2091) | 488 | 633 | 488 | 485 | 1.01 |
| haz_tab_blade | 5708 (173) | 61 | 61 | 55 | 485 | 0.13 |
| haz_blade_L_head | 20843 (0) | 1437 | 1437 | 1437 | 485 | 2.96 |
| haz_blade_R_head | 21056 (0) | 1408 | 1408 | 1408 | 485 | 2.90 |
| bend_outer | 8627 (0) | 322 | 322 | 322 | 725 | 0.44 |

**unicrown t=1.2 R=110 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 105985 (4943) | 2592 | 2592 | 2592 | 725 | 3.57 |
| haz_blade_L_dropout | 6280 (251) | 1754 | 1754 | 1754 | 485 | 3.62 |
| haz_blade_R_dropout | 6421 (255) | 164 | 164 | 164 | 485 | 0.34 |
| haz_ring_steerer | 5520 (2091) | 942 | 1171 | 942 | 485 | 1.94 |
| haz_tab_blade | 5708 (173) | 2746 | 2746 | 1607 | 485 | 5.66 |
| haz_blade_L_head | 20843 (0) | 3657 | 3657 | 3657 | 485 | 7.54 |
| haz_blade_R_head | 21056 (0) | 1959 | 1959 | 1959 | 485 | 4.04 |
| bend_outer | 8627 (0) | 992 | 992 | 992 | 725 | 1.37 |

**unicrown t=1.2 R=130 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 97123 (4968) | 1780 | 1780 | 1780 | 725 | 2.46 |
| haz_blade_L_dropout | 6288 (255) | 173 | 173 | 173 | 485 | 0.36 |
| haz_blade_R_dropout | 6430 (270) | 165 | 165 | 165 | 485 | 0.34 |
| haz_ring_steerer | 4720 (2052) | 431 | 591 | 431 | 485 | 0.89 |
| haz_tab_blade | 5689 (172) | 64 | 64 | 55 | 485 | 0.13 |
| haz_blade_L_head | 17768 (0) | 1353 | 1353 | 1353 | 485 | 2.79 |
| haz_blade_R_head | 17916 (0) | 1350 | 1350 | 1350 | 485 | 2.78 |
| bend_outer | 9285 (0) | 304 | 304 | 304 | 725 | 0.42 |

**unicrown t=1.2 R=130 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 97123 (4968) | 1780 | 1780 | 1780 | 725 | 2.46 |
| haz_blade_L_dropout | 6288 (255) | 173 | 173 | 173 | 485 | 0.36 |
| haz_blade_R_dropout | 6430 (270) | 165 | 165 | 165 | 485 | 0.34 |
| haz_ring_steerer | 4720 (2052) | 431 | 591 | 431 | 485 | 0.89 |
| haz_tab_blade | 5689 (172) | 64 | 64 | 55 | 485 | 0.13 |
| haz_blade_L_head | 17768 (0) | 1353 | 1353 | 1353 | 485 | 2.79 |
| haz_blade_R_head | 17916 (0) | 1350 | 1350 | 1350 | 485 | 2.78 |
| bend_outer | 9285 (0) | 304 | 304 | 304 | 725 | 0.42 |

**unicrown t=1.2 R=130 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 97123 (4968) | 4408 | 4408 | 4408 | 725 | 6.08 |
| haz_blade_L_dropout | 6288 (255) | 1752 | 1752 | 1752 | 485 | 3.61 |
| haz_blade_R_dropout | 6430 (270) | 165 | 165 | 165 | 485 | 0.34 |
| haz_ring_steerer | 4720 (2052) | 820 | 1089 | 820 | 485 | 1.69 |
| haz_tab_blade | 5689 (172) | 2832 | 2832 | 1602 | 485 | 5.84 |
| haz_blade_L_head | 17768 (0) | 3571 | 3571 | 3571 | 485 | 7.36 |
| haz_blade_R_head | 17916 (0) | 1782 | 1782 | 1782 | 485 | 3.67 |
| bend_outer | 9285 (0) | 938 | 938 | 938 | 725 | 1.29 |

**unicrown t=1.4 R=90 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 91327 (5218) | 1376 | 1376 | 1376 | 725 | 1.90 |
| haz_blade_L_dropout | 6562 (266) | 139 | 139 | 139 | 485 | 0.29 |
| haz_blade_R_dropout | 6934 (306) | 141 | 141 | 141 | 485 | 0.29 |
| haz_ring_steerer | 4344 (2264) | 524 | 629 | 524 | 485 | 1.08 |
| haz_tab_blade | 5863 (149) | 55 | 55 | 48 | 485 | 0.11 |
| haz_blade_L_head | 15770 (0) | 1151 | 1151 | 1151 | 485 | 2.37 |
| haz_blade_R_head | 15989 (0) | 1146 | 1146 | 1146 | 485 | 2.36 |
| bend_outer | 8791 (0) | 291 | 291 | 291 | 725 | 0.40 |

**unicrown t=1.4 R=90 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 91327 (5218) | 1376 | 1376 | 1376 | 725 | 1.90 |
| haz_blade_L_dropout | 6562 (266) | 139 | 139 | 139 | 485 | 0.29 |
| haz_blade_R_dropout | 6934 (306) | 141 | 141 | 141 | 485 | 0.29 |
| haz_ring_steerer | 4344 (2264) | 524 | 629 | 524 | 485 | 1.08 |
| haz_tab_blade | 5863 (149) | 55 | 55 | 48 | 485 | 0.11 |
| haz_blade_L_head | 15770 (0) | 1151 | 1151 | 1151 | 485 | 2.37 |
| haz_blade_R_head | 15989 (0) | 1146 | 1146 | 1146 | 485 | 2.36 |
| bend_outer | 8791 (0) | 291 | 291 | 291 | 725 | 0.40 |

**unicrown t=1.4 R=90 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 91327 (5218) | 2764 | 2764 | 2764 | 725 | 3.81 |
| haz_blade_L_dropout | 6562 (266) | 1388 | 1388 | 1388 | 485 | 2.86 |
| haz_blade_R_dropout | 6934 (306) | 141 | 141 | 141 | 485 | 0.29 |
| haz_ring_steerer | 4344 (2264) | 994 | 1158 | 994 | 485 | 2.05 |
| haz_tab_blade | 5863 (149) | 2217 | 2217 | 1272 | 485 | 4.57 |
| haz_blade_L_head | 15770 (0) | 2946 | 2946 | 2946 | 485 | 6.07 |
| haz_blade_R_head | 15989 (0) | 1550 | 1550 | 1550 | 485 | 3.20 |
| bend_outer | 8791 (0) | 883 | 883 | 883 | 725 | 1.22 |

**unicrown t=1.4 R=110 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 106365 (4995) | 1287 | 1287 | 1287 | 725 | 1.77 |
| haz_blade_L_dropout | 6423 (286) | 136 | 136 | 136 | 485 | 0.28 |
| haz_blade_R_dropout | 6719 (290) | 139 | 139 | 139 | 485 | 0.29 |
| haz_ring_steerer | 5513 (2136) | 465 | 630 | 465 | 485 | 0.96 |
| haz_tab_blade | 5718 (166) | 55 | 55 | 48 | 485 | 0.11 |
| haz_blade_L_head | 20827 (0) | 1429 | 1429 | 1429 | 485 | 2.95 |
| haz_blade_R_head | 20845 (0) | 1400 | 1400 | 1400 | 485 | 2.89 |
| bend_outer | 8680 (0) | 268 | 268 | 268 | 725 | 0.37 |

**unicrown t=1.4 R=110 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 106365 (4995) | 1287 | 1287 | 1287 | 725 | 1.77 |
| haz_blade_L_dropout | 6423 (286) | 136 | 136 | 136 | 485 | 0.28 |
| haz_blade_R_dropout | 6719 (290) | 139 | 139 | 139 | 485 | 0.29 |
| haz_ring_steerer | 5513 (2136) | 465 | 630 | 465 | 485 | 0.96 |
| haz_tab_blade | 5718 (166) | 55 | 55 | 48 | 485 | 0.11 |
| haz_blade_L_head | 20827 (0) | 1429 | 1429 | 1429 | 485 | 2.95 |
| haz_blade_R_head | 20845 (0) | 1400 | 1400 | 1400 | 485 | 2.89 |
| bend_outer | 8680 (0) | 268 | 268 | 268 | 725 | 0.37 |

**unicrown t=1.4 R=110 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 106365 (4995) | 2622 | 2622 | 2622 | 725 | 3.62 |
| haz_blade_L_dropout | 6423 (286) | 1375 | 1375 | 1375 | 485 | 2.83 |
| haz_blade_R_dropout | 6719 (290) | 139 | 139 | 139 | 485 | 0.29 |
| haz_ring_steerer | 5513 (2136) | 907 | 1165 | 907 | 485 | 1.87 |
| haz_tab_blade | 5718 (166) | 2378 | 2378 | 1315 | 485 | 4.90 |
| haz_blade_L_head | 20827 (0) | 3626 | 3626 | 3626 | 485 | 7.48 |
| haz_blade_R_head | 20845 (0) | 1958 | 1958 | 1958 | 485 | 4.04 |
| bend_outer | 8680 (0) | 819 | 819 | 819 | 725 | 1.13 |

**unicrown t=1.4 R=130 - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 97351 (5025) | 1816 | 1816 | 1816 | 725 | 2.50 |
| haz_blade_L_dropout | 6437 (285) | 135 | 135 | 135 | 485 | 0.28 |
| haz_blade_R_dropout | 6636 (283) | 129 | 129 | 129 | 485 | 0.27 |
| haz_ring_steerer | 4793 (2054) | 453 | 593 | 453 | 485 | 0.93 |
| haz_tab_blade | 5651 (173) | 56 | 56 | 48 | 485 | 0.11 |
| haz_blade_L_head | 17938 (0) | 1339 | 1339 | 1339 | 485 | 2.76 |
| haz_blade_R_head | 17963 (0) | 1386 | 1386 | 1386 | 485 | 2.86 |
| bend_outer | 9382 (0) | 260 | 260 | 260 | 725 | 0.36 |

**unicrown t=1.4 R=130 - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 97351 (5025) | 1816 | 1816 | 1816 | 725 | 2.50 |
| haz_blade_L_dropout | 6437 (285) | 135 | 135 | 135 | 485 | 0.28 |
| haz_blade_R_dropout | 6636 (283) | 129 | 129 | 129 | 485 | 0.27 |
| haz_ring_steerer | 4793 (2054) | 453 | 593 | 453 | 485 | 0.93 |
| haz_tab_blade | 5651 (173) | 56 | 56 | 48 | 485 | 0.11 |
| haz_blade_L_head | 17938 (0) | 1339 | 1339 | 1339 | 485 | 2.76 |
| haz_blade_R_head | 17963 (0) | 1386 | 1386 | 1386 | 485 | 2.86 |
| bend_outer | 9382 (0) | 260 | 260 | 260 | 725 | 0.36 |

**unicrown t=1.4 R=130 - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 97351 (5025) | 4353 | 4353 | 4353 | 725 | 6.00 |
| haz_blade_L_dropout | 6437 (285) | 1335 | 1335 | 1335 | 485 | 2.75 |
| haz_blade_R_dropout | 6636 (283) | 129 | 129 | 129 | 485 | 0.27 |
| haz_ring_steerer | 4793 (2054) | 862 | 1110 | 862 | 485 | 1.78 |
| haz_tab_blade | 5651 (173) | 2408 | 2408 | 1340 | 485 | 4.96 |
| haz_blade_L_head | 17938 (0) | 3523 | 3523 | 3523 | 485 | 7.26 |
| haz_blade_R_head | 17963 (0) | 1836 | 1836 | 1836 | 485 | 3.79 |
| bend_outer | 9382 (0) | 804 | 804 | 804 | 725 | 1.11 |

**unicrown t=1.55 R=100 (drawing) - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 107083 (4954) | 1109 | 1109 | 1109 | 725 | 1.53 |
| haz_blade_L_dropout | 6928 (480) | 42 | 49 | 42 | 485 | 0.09 |
| haz_blade_R_dropout | 7039 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 5484 (2271) | 901 | 952 | 901 | 485 | 1.86 |
| haz_tab_blade | 5701 (175) | 53 | 53 | 44 | 485 | 0.11 |
| haz_blade_L_head | 22401 (0) | 2485 | 2485 | 2485 | 485 | 5.12 |
| haz_blade_R_head | 22669 (0) | 2480 | 2480 | 2480 | 485 | 5.11 |
| bend_outer | 11179 (0) | 256 | 256 | 256 | 725 | 0.35 |

**unicrown t=1.55 R=100 (drawing) - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 107083 (4954) | 1109 | 1109 | 1109 | 725 | 1.53 |
| haz_blade_L_dropout | 6928 (480) | 42 | 49 | 42 | 485 | 0.09 |
| haz_blade_R_dropout | 7039 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 5484 (2271) | 901 | 952 | 901 | 485 | 1.86 |
| haz_tab_blade | 5701 (175) | 53 | 53 | 44 | 485 | 0.11 |
| haz_blade_L_head | 22401 (0) | 2485 | 2485 | 2485 | 485 | 5.12 |
| haz_blade_R_head | 22669 (0) | 2480 | 2480 | 2480 | 485 | 5.11 |
| bend_outer | 11179 (0) | 256 | 256 | 256 | 725 | 0.35 |

**unicrown t=1.55 R=100 (drawing) - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 107083 (4954) | 2892 | 2892 | 2892 | 725 | 3.99 |
| haz_blade_L_dropout | 6928 (480) | 522 | 540 | 522 | 485 | 1.08 |
| haz_blade_R_dropout | 7039 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 5484 (2271) | 1663 | 1772 | 1663 | 485 | 3.43 |
| haz_tab_blade | 5701 (175) | 2253 | 2253 | 1193 | 485 | 4.65 |
| haz_blade_L_head | 22401 (0) | 4860 | 4860 | 4860 | 485 | 10.02 |
| haz_blade_R_head | 22669 (0) | 4174 | 4174 | 4174 | 485 | 8.61 |
| bend_outer | 11179 (0) | 747 | 747 | 747 | 725 | 1.03 |

**unicrown t=1.55 R=100 head=3 (drawing) - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 115651 (4951) | 1031 | 1031 | 1031 | 725 | 1.42 |
| haz_blade_L_dropout | 6928 (480) | 42 | 49 | 42 | 485 | 0.09 |
| haz_blade_R_dropout | 7040 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 5464 (2271) | 797 | 963 | 797 | 485 | 1.64 |
| haz_tab_blade | 5698 (175) | 53 | 53 | 45 | 485 | 0.11 |
| haz_blade_L_head | 25640 (0) | 932 | 932 | 932 | 485 | 1.92 |
| haz_blade_R_head | 25770 (0) | 944 | 944 | 944 | 485 | 1.95 |
| bend_outer | 11179 (0) | 256 | 256 | 256 | 725 | 0.35 |

**unicrown t=1.55 R=100 head=3 (drawing) - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 115651 (4951) | 1031 | 1031 | 1031 | 725 | 1.42 |
| haz_blade_L_dropout | 6928 (480) | 42 | 49 | 42 | 485 | 0.09 |
| haz_blade_R_dropout | 7040 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 5464 (2271) | 797 | 963 | 797 | 485 | 1.64 |
| haz_tab_blade | 5698 (175) | 53 | 53 | 45 | 485 | 0.11 |
| haz_blade_L_head | 25640 (0) | 932 | 932 | 932 | 485 | 1.92 |
| haz_blade_R_head | 25770 (0) | 944 | 944 | 944 | 485 | 1.95 |
| bend_outer | 11179 (0) | 256 | 256 | 256 | 725 | 0.35 |

**unicrown t=1.55 R=100 head=3 (drawing) - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 115651 (4951) | 2862 | 2862 | 2862 | 725 | 3.95 |
| haz_blade_L_dropout | 6928 (480) | 522 | 540 | 522 | 485 | 1.08 |
| haz_blade_R_dropout | 7040 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 5464 (2271) | 1509 | 1789 | 1509 | 485 | 3.11 |
| haz_tab_blade | 5698 (175) | 2253 | 2253 | 1193 | 485 | 4.65 |
| haz_blade_L_head | 25640 (0) | 2383 | 2383 | 2383 | 485 | 4.91 |
| haz_blade_R_head | 25770 (0) | 1304 | 1304 | 1304 | 485 | 2.69 |
| bend_outer | 11179 (0) | 751 | 751 | 751 | 725 | 1.04 |

**unicrown t=1.55 R=100 head=4 (drawing) - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 112625 (4975) | 565 | 727 | 565 | 725 | 0.78 |
| haz_blade_L_dropout | 6927 (480) | 42 | 49 | 42 | 485 | 0.09 |
| haz_blade_R_dropout | 7024 (490) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 3799 (2177) | 559 | 875 | 559 | 485 | 1.15 |
| haz_tab_blade | 5689 (164) | 52 | 52 | 43 | 485 | 0.11 |
| haz_blade_L_head | 23207 (0) | 604 | 604 | 604 | 485 | 1.25 |
| haz_blade_R_head | 23344 (0) | 604 | 604 | 604 | 485 | 1.24 |
| bend_outer | 11073 (0) | 259 | 259 | 259 | 725 | 0.36 |

**unicrown t=1.55 R=100 head=4 (drawing) - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 112625 (4975) | 565 | 727 | 565 | 725 | 0.78 |
| haz_blade_L_dropout | 6927 (480) | 42 | 49 | 42 | 485 | 0.09 |
| haz_blade_R_dropout | 7024 (490) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 3799 (2177) | 559 | 875 | 559 | 485 | 1.15 |
| haz_tab_blade | 5689 (164) | 52 | 52 | 43 | 485 | 0.11 |
| haz_blade_L_head | 23207 (0) | 604 | 604 | 604 | 485 | 1.25 |
| haz_blade_R_head | 23344 (0) | 604 | 604 | 604 | 485 | 1.24 |
| bend_outer | 11073 (0) | 259 | 259 | 259 | 725 | 0.36 |

**unicrown t=1.55 R=100 head=4 (drawing) - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 112625 (4975) | 1088 | 1335 | 1088 | 725 | 1.50 |
| haz_blade_L_dropout | 6927 (480) | 522 | 540 | 522 | 485 | 1.08 |
| haz_blade_R_dropout | 7024 (490) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 3799 (2177) | 1103 | 1625 | 1103 | 485 | 2.27 |
| haz_tab_blade | 5689 (164) | 2245 | 2245 | 1178 | 485 | 4.63 |
| haz_blade_L_head | 23207 (0) | 1991 | 1991 | 1991 | 485 | 4.10 |
| haz_blade_R_head | 23344 (0) | 727 | 727 | 727 | 485 | 1.50 |
| bend_outer | 11073 (0) | 781 | 781 | 781 | 725 | 1.08 |

**unicrown t=1.55 R=100 head=5 (drawing) - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 115748 (4970) | 463 | 727 | 463 | 725 | 0.64 |
| haz_blade_L_dropout | 6927 (480) | 42 | 49 | 42 | 485 | 0.09 |
| haz_blade_R_dropout | 7040 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 3792 (2177) | 538 | 874 | 538 | 485 | 1.11 |
| haz_tab_blade | 5675 (163) | 52 | 52 | 43 | 485 | 0.11 |
| haz_blade_L_head | 24937 (0) | 253 | 253 | 253 | 485 | 0.52 |
| haz_blade_R_head | 24660 (0) | 250 | 250 | 250 | 485 | 0.52 |
| bend_outer | 11073 (0) | 262 | 262 | 262 | 725 | 0.36 |

**unicrown t=1.55 R=100 head=5 (drawing) - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 115748 (4970) | 463 | 727 | 463 | 725 | 0.64 |
| haz_blade_L_dropout | 6927 (480) | 42 | 49 | 42 | 485 | 0.09 |
| haz_blade_R_dropout | 7040 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 3792 (2177) | 538 | 874 | 538 | 485 | 1.11 |
| haz_tab_blade | 5675 (163) | 52 | 52 | 43 | 485 | 0.11 |
| haz_blade_L_head | 24937 (0) | 253 | 253 | 253 | 485 | 0.52 |
| haz_blade_R_head | 24660 (0) | 250 | 250 | 250 | 485 | 0.52 |
| bend_outer | 11073 (0) | 262 | 262 | 262 | 725 | 0.36 |

**unicrown t=1.55 R=100 head=5 (drawing) - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 115748 (4970) | 880 | 1335 | 880 | 725 | 1.21 |
| haz_blade_L_dropout | 6927 (480) | 522 | 540 | 522 | 485 | 1.08 |
| haz_blade_R_dropout | 7040 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 3792 (2177) | 1048 | 1621 | 1048 | 485 | 2.16 |
| haz_tab_blade | 5675 (163) | 2246 | 2246 | 1178 | 485 | 4.63 |
| haz_blade_L_head | 24937 (0) | 725 | 725 | 725 | 485 | 1.50 |
| haz_blade_R_head | 24660 (0) | 428 | 428 | 428 | 485 | 0.88 |
| bend_outer | 11073 (0) | 785 | 785 | 785 | 725 | 1.08 |

**unicrown t=1.55 R=100 head=solid (drawing) - static_bending**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 86611 (4945) | 448 | 842 | 448 | 725 | 0.62 |
| haz_blade_L_dropout | 6928 (480) | 42 | 49 | 42 | 485 | 0.09 |
| haz_blade_R_dropout | 7041 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 2954 (2122) | 547 | 934 | 435 | 485 | 1.13 |
| haz_tab_blade | 5672 (176) | 52 | 52 | 43 | 485 | 0.11 |
| haz_blade_L_head | 20783 (0) | 248 | 248 | 248 | 485 | 0.51 |
| haz_blade_R_head | 20950 (0) | 251 | 251 | 251 | 485 | 0.52 |
| bend_outer | 10970 (0) | 268 | 268 | 268 | 725 | 0.37 |

**unicrown t=1.55 R=100 head=solid (drawing) - braking**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 86611 (4945) | 448 | 842 | 448 | 725 | 0.62 |
| haz_blade_L_dropout | 6928 (480) | 42 | 49 | 42 | 485 | 0.09 |
| haz_blade_R_dropout | 7041 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 2954 (2122) | 547 | 934 | 435 | 485 | 1.13 |
| haz_tab_blade | 5672 (176) | 52 | 52 | 43 | 485 | 0.11 |
| haz_blade_L_head | 20783 (0) | 248 | 248 | 248 | 485 | 0.51 |
| haz_blade_R_head | 20950 (0) | 251 | 251 | 251 | 485 | 0.52 |
| bend_outer | 10970 (0) | 268 | 268 | 268 | 725 | 0.37 |

**unicrown t=1.55 R=100 head=solid (drawing) - disc_brake**

| region | elements (excl. near BC) | peak vM (MPa) | raw peak incl. BC zone | hot-spot peak | yield (MPa) | utilisation |
|---|---|---|---|---|---|---|
| body | 86611 (4945) | 832 | 1586 | 832 | 725 | 1.15 |
| haz_blade_L_dropout | 6928 (480) | 522 | 540 | 522 | 485 | 1.08 |
| haz_blade_R_dropout | 7041 (472) | 42 | 50 | 42 | 485 | 0.09 |
| haz_ring_steerer | 2954 (2122) | 1035 | 1769 | 838 | 485 | 2.13 |
| haz_tab_blade | 5672 (176) | 2248 | 2248 | 1179 | 485 | 4.64 |
| haz_blade_L_head | 20783 (0) | 715 | 715 | 715 | 485 | 1.47 |
| haz_blade_R_head | 20950 (0) | 252 | 252 | 252 | 485 | 0.52 |
| bend_outer | 10970 (0) | 808 | 808 | 808 | 725 | 1.11 |
