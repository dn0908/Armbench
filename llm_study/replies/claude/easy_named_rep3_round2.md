The scored set isn't the JSON I gave in my last reply (that one used splits like 0.30/0.30/0.35 and base_x 0.15–0.20). I've taken the simulated results as the baseline and built on them.

What the results show
The torque model fits exactly. Design 1 (L = 0.93, w = 0.020) works out to 9.81 × (1·L + 0.35·l1 + 0.35·(l1+l2) + tube mass) = 12.97 N·m, which matches the simulation. Torque goes up about 0.069 N·m per mm of width at L = 0.93.
Sag stops improving at about 50 mm width. Designs 6 and 7 both sag 4.99 mm, so going past roughly 0.055 only adds torque.
Reach behaves cleanly with the 1 cm tolerance. Design 14 (0.73 m) reached the 0.738 m target, so L only needs to be about 0.5 cm above (target distance − 1 cm). Earlier designs carried unneeded length.
Full reach needs L = 0.93. Design 8 at 0.92 failed one target for a joint-limit or table reason, so I keep the proven 0.93 geometry for all full-reach designs.
The front has two kinds of gaps. There are missing miss-levels (4, 12, 13, 18, 21 and 22 misses), and the existing levels carry extra length.
New designs
Full reach, w = 0.045: fills the gap between designs 5 and 6.
Full reach, l1/l2 shifted 1 cm toward l2 (slightly lower motor moment), w = 0.0225: fills the gap between designs 1 and 2.
Full reach, w = 0.055: should be at or just below design 6's minimum sag.
1 miss, L trimmed from 0.84 to 0.825, w = 0.030: lower torque than design 9 at the same coverage.
1 miss, L = 0.825, w = 0.045: low-sag one-miss design.
1 miss, L = 0.825, w = 0.020: lowest-torque one-miss design.
2 misses, L trimmed from 0.78 to 0.77, w = 0.025: lighter than design 12.
2 misses, L = 0.77, w = 0.045: low-sag version.
3 misses, L = 0.757 (just covers the 0.763 m target), w = 0.030.
4 misses, L = 0.746: a new level, w = 0.035.
5–6 misses, L = 0.727, w = 0.030: shorter than design 14.
11 misses, L = 0.62, w = 0.020: lighter than design 18.
11 misses, L = 0.62, w = 0.035: lower sag than design 18.
12 misses, L = 0.595: a new level.
13 misses, L = 0.57: a new level.
14 misses, L = 0.535, w = 0.022: should dominate design 19.
18 misses, L = 0.50: a new level between 0.535 and 0.30.
21 misses, L = 0.45: a new level.
22 misses, L = 0.41: a new level near the minimum-length extreme.
7 misses, L = 0.705, w = 0.025: lower-torque version of design 15.
json
{"designs": [
{"l1": 0.24, "l2": 0.27, "l3": 0.42, "width": 0.045, "base_x": 0.20, "rationale": "Full reach, fills width gap between 0.040 and 0.050 on the torque/sag curve"},
{"l1": 0.23, "l2": 0.28, "l3": 0.42, "width": 0.0225, "base_x": 0.20, "rationale": "Full reach, motors nudged toward shoulder, fills gap between 20 and 25 mm tubes"},
{"l1": 0.24, "l2": 0.27, "l3": 0.42, "width": 0.055, "base_x": 0.20, "rationale": "Full reach at the sag-minimum width"},
{"l1": 0.21, "l2": 0.245, "l3": 0.37, "width": 0.030, "base_x": 0.20, "rationale": "One miss with L trimmed to 0.825 (needs 0.819): less torque than the 0.84 m arm"},
{"l1": 0.21, "l2": 0.245, "l3": 0.37, "width": 0.045, "base_x": 0.20, "rationale": "One miss, trimmed length, low-sag tube"},
{"l1": 0.21, "l2": 0.245, "l3": 0.37, "width": 0.020, "base_x": 0.20, "rationale": "One miss, trimmed length, lightest tube for minimum torque"},
{"l1": 0.20, "l2": 0.225, "l3": 0.345, "width": 0.025, "base_x": 0.20, "rationale": "Two misses with L trimmed to 0.77 (needs 0.765), light tube"},
{"l1": 0.20, "l2": 0.225, "l3": 0.345, "width": 0.045, "base_x": 0.20, "rationale": "Two misses, trimmed length, low-sag tube"},
{"l1": 0.195, "l2": 0.222, "l3": 0.34, "width": 0.030, "base_x": 0.20, "rationale": "Three misses at minimal L = 0.757 (needs 0.753)"},
{"l1": 0.19, "l2": 0.22, "l3": 0.336, "width": 0.035, "base_x": 0.20, "rationale": "New four-miss level at L = 0.746 (needs 0.742)"},
{"l1": 0.185, "l2": 0.215, "l3": 0.327, "width": 0.030, "base_x": 0.20, "rationale": "Five to six misses at L = 0.727, shorter and lighter than the 0.73 m arm"},
{"l1": 0.16, "l2": 0.18, "l3": 0.28, "width": 0.020, "base_x": 0.20, "rationale": "Eleven misses at L = 0.62 with thinnest tube for lower torque"},
{"l1": 0.16, "l2": 0.18, "l3": 0.28, "width": 0.035, "base_x": 0.20, "rationale": "Eleven misses at L = 0.62 with stiffer tube for lower sag"},
{"l1": 0.155, "l2": 0.17, "l3": 0.27, "width": 0.025, "base_x": 0.20, "rationale": "New twelve-miss level at L = 0.595 (needs 0.590)"},
{"l1": 0.15, "l2": 0.165, "l3": 0.255, "width": 0.025, "base_x": 0.20, "rationale": "New thirteen-miss level at L = 0.57 (needs 0.566)"},
{"l1": 0.14, "l2": 0.155, "l3": 0.24, "width": 0.022, "base_x": 0.20, "rationale": "Fourteen misses at L = 0.535 with thinner tube, should dominate the 0.545 m arm"},
{"l1": 0.13, "l2": 0.145, "l3": 0.225, "width": 0.020, "base_x": 0.20, "rationale": "New eighteen-miss level at L = 0.50 (needs 0.495)"},
{"l1": 0.12, "l2": 0.13, "l3": 0.20, "width": 0.020, "base_x": 0.20, "rationale": "New twenty-one-miss level at L = 0.45 (needs 0.446)"},
{"l1": 0.11, "l2": 0.12, "l3": 0.18, "width": 0.020, "base_x": 0.20, "rationale": "New twenty-two-miss level at L = 0.41 (needs 0.403)"},
{"l1": 0.18, "l2": 0.21, "l3": 0.315, "width": 0.025, "base_x": 0.20, "rationale": "Seven misses at L = 0.705 with thinner tube for lower torque"}
]}
