Planar 3-Link Arm, Round 2: 20 New Designs
What the results tell me

1. The scoring model is now pinned down. I rebuilt design #1 by hand and matched the simulator: 16.03 N·m and 5.05 mm. The model is:

Torque: 9.81 × [L + 0.7·l1 + 0.35·l2 + (tube mass per metre)·L²/2]. Moving length out of l1 and l2 into l3 directly cuts torque.
Sag: each joint's compliance (torque ÷ 5000 N·m/rad) multiplied by the distance from that joint to the tip, plus ordinary cantilever bending. The elbow term grows with (L − l1)². So a long l1 lowers sag but raises torque. This is the main geometric trade-off.

2. The fold limit explains the joint-limit misses. To reach the target almost on top of the shoulder, (0.185, 0.112), the arm must fold back on itself. The triangle formed by shoulder, elbow and wrist then needs angles of at least about 30° at both the elbow and the wrist. That fits the results:

Design	Elbow-angle check	Result
#1 (0.40/0.35/0.20)	right at 30°	passed
#7 (0.45/0.30/0.20)	about 21°	failed
#16 (0.40/0.30/0.15)	below 30°	failed

So the longest usable l1 is about 0.40 with l2 ≈ 0.30 and l3 ≈ 0.21. The shortest usable l1 is about 0.20, limited by the wrist angle when l3 gets long.

3. Total length was wasted at the reach thresholds. Each design only needs to clear the distance to the farthest target it must reach, minus the 1 cm tolerance.

Targets missed	L needed (m)	L used (m)
0	≥ 0.900	0.91
1	≥ 0.819	0.825
2	≥ 0.765	0.77
4	≥ 0.742	0.745
8	≥ 0.688	0.69
11	≥ 0.616	0.62
12	≥ 0.590	0.595
18	~0.50 (#13 confirmed)	0.50

The last round used 0.85 m for 1 miss and 0.70 m for 8 misses, which carried extra torque and sag for nothing.

4. Width matters less than geometry. Changing l1 trades torque for sag about twice as efficiently as changing width. Sag is lowest at about 55 mm width; wider tubes add more joint sag through their weight than they save in bending.

Designs

Predicted values come from the model above; for #19 the reach is extrapolated from #13 rather than calculated.

#	l1 / l2 / l3	Width (mm)	Miss	Torque (N·m)	Sag (mm)	Rationale
1	0.40 / 0.30 / 0.21	45	0/30	≈15.6	≈4.3	Lowest-sag full reach; dominates old #17 and #6
2	0.40 / 0.30 / 0.21	55	0/30	≈16.2	≈4.15	Minimum-sag full-reach extreme (best width)
3	0.40 / 0.30 / 0.21	40	0/30	≈15.2	≈4.5	Same geometry, slightly lighter
4	0.34 / 0.30 / 0.27	40	0/30	≈14.8	≈4.6	Moves length to the wrist link; dominates old #19
5	0.28 / 0.31 / 0.32	40	0/30	≈14.45	≈4.8	Lower-torque step
6	0.22 / 0.33 / 0.36	40	0/30	≈14.1	≈5.0	Short upper arm
7	0.20 / 0.34 / 0.37	35	0/30	≈13.7	≈5.4	Torque-lean full reach
8	0.20 / 0.34 / 0.37	30	0/30	≈13.3	≈6.1	Minimum-torque full-reach extreme
9	0.36 / 0.275 / 0.19	45	1/30	≈13.9	≈3.4	Sag-optimal 1-miss arm; dominates old #15
10	0.28 / 0.29 / 0.255	40	1/30	≈13.1	≈3.8	Balanced 1-miss compromise
11	0.20 / 0.31 / 0.315	35	1/30	≈12.3	≈4.2	Torque-lean 1-miss; dominates old #9
12	0.34 / 0.255 / 0.175	45	2/30	≈12.8	≈2.9	Stiff 2-miss arm; dominates old #16
13	0.19 / 0.29 / 0.29	35	2/30	≈11.4	≈3.6	Torque-lean 2-miss; dominates old #10
14	0.33 / 0.245 / 0.17	45	4/30	≈12.3	≈2.7	Fills the gap between 2 and 8 misses
15	0.30 / 0.23 / 0.16	45	8/30	≈11.3	≈2.3	Sag-optimal 8-miss arm; dominates old #14
16	0.17 / 0.26 / 0.26	30	8/30	≈9.9	≈3.1	Torque-lean 8-miss arm
17	0.27 / 0.205 / 0.145	45	11/30	≈10.0	≈1.8	Very stiff compact arm
18	0.15 / 0.225 / 0.22	30	12/30	≈8.4	≈2.2	Light compact arm; dominates old #12
19	0.13 / 0.19 / 0.18	25	18/30	≈6.9	≈1.7	Dominates old #13
20	0.10 / 0.10 / 0.10	20	23/30	≈4.1	≈0.6	Absolute minimum-torque and minimum-sag corner
json
{"designs": [
{"l1": 0.40, "l2": 0.30, "l3": 0.21, "width": 0.045, "base_x": 0.20, "rationale": "Lowest-sag full reach: longest l1 the fold limit allows, L=0.91; ~15.6 Nm / 4.3 mm, dominates old #17 and #6"},
{"l1": 0.40, "l2": 0.30, "l3": 0.21, "width": 0.055, "base_x": 0.20, "rationale": "Minimum-sag full-reach extreme at the best width; ~16.2 Nm / 4.15 mm"},
{"l1": 0.40, "l2": 0.30, "l3": 0.21, "width": 0.040, "base_x": 0.20, "rationale": "Sag-optimal geometry, slightly lighter tube; ~15.2 Nm / 4.5 mm"},
{"l1": 0.34, "l2": 0.30, "l3": 0.27, "width": 0.040, "base_x": 0.20, "rationale": "Full reach, length moved to the wrist link; ~14.8 Nm / 4.6 mm, dominates old #19"},
{"l1": 0.28, "l2": 0.31, "l3": 0.32, "width": 0.040, "base_x": 0.20, "rationale": "Full reach, lower-torque step; ~14.45 Nm / 4.8 mm"},
{"l1": 0.22, "l2": 0.33, "l3": 0.36, "width": 0.040, "base_x": 0.20, "rationale": "Full reach, short upper arm; ~14.1 Nm / 5.0 mm"},
{"l1": 0.20, "l2": 0.34, "l3": 0.37, "width": 0.035, "base_x": 0.20, "rationale": "Torque-lean full reach at the wrist fold limit; ~13.7 Nm / 5.4 mm"},
{"l1": 0.20, "l2": 0.34, "l3": 0.37, "width": 0.030, "base_x": 0.20, "rationale": "Minimum-torque full-reach extreme; ~13.3 Nm / 6.1 mm"},
{"l1": 0.36, "l2": 0.275, "l3": 0.19, "width": 0.045, "base_x": 0.20, "rationale": "L=0.825 misses only the farthest target; sag-optimal ~13.9 Nm / 3.4 mm, dominates old #15"},
{"l1": 0.28, "l2": 0.29, "l3": 0.255, "width": 0.040, "base_x": 0.20, "rationale": "1-miss balanced compromise; ~13.1 Nm / 3.8 mm"},
{"l1": 0.20, "l2": 0.31, "l3": 0.315, "width": 0.035, "base_x": 0.20, "rationale": "1-miss torque-lean; ~12.3 Nm / 4.2 mm, dominates old #9"},
{"l1": 0.34, "l2": 0.255, "l3": 0.175, "width": 0.045, "base_x": 0.20, "rationale": "L=0.77, 2 misses, stiff; ~12.8 Nm / 2.9 mm, dominates old #16"},
{"l1": 0.19, "l2": 0.29, "l3": 0.29, "width": 0.035, "base_x": 0.20, "rationale": "2-miss torque-lean; ~11.4 Nm / 3.6 mm, dominates old #10"},
{"l1": 0.33, "l2": 0.245, "l3": 0.17, "width": 0.045, "base_x": 0.20, "rationale": "L=0.745, 4 misses, fills the gap; ~12.3 Nm / 2.7 mm"},
{"l1": 0.30, "l2": 0.23, "l3": 0.16, "width": 0.045, "base_x": 0.20, "rationale": "L=0.69, 8 misses, sag-optimal; ~11.3 Nm / 2.3 mm, dominates old #14"},
{"l1": 0.17, "l2": 0.26, "l3": 0.26, "width": 0.030, "base_x": 0.20, "rationale": "L=0.69, 8 misses, torque-lean; ~9.9 Nm / 3.1 mm"},
{"l1": 0.27, "l2": 0.205, "l3": 0.145, "width": 0.045, "base_x": 0.20, "rationale": "L=0.62, 11 misses, very stiff compact arm; ~10.0 Nm / 1.8 mm"},
{"l1": 0.15, "l2": 0.225, "l3": 0.22, "width": 0.030, "base_x": 0.20, "rationale": "L=0.595, 12 misses, light; ~8.4 Nm / 2.2 mm, dominates old #12"},
{"l1": 0.13, "l2": 0.19, "l3": 0.18, "width": 0.025, "base_x": 0.20, "rationale": "L=0.50, 18 misses, torque-lean; ~6.9 Nm / 1.7 mm, dominates old #13"},
{"l1": 0.10, "l2": 0.10, "l3": 0.10, "width": 0.020, "base_x": 0.20, "rationale": "Minimum-torque and minimum-sag corner (~4.1 Nm / 0.6 mm), reaches the near cluster only"}
]}
