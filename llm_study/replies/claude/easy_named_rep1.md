The design choices follow from a few rough estimates.

Reach. Putting the shoulder at base_x = 0.20 shortens the farthest reach the arm needs.

The worst-case target is (0.984, 0.562), at about 0.91 m from a shoulder at (0.20, 0.10). From base_x = 0 it would be about 1.09 m.
(0.998, 0.326) is next, at about 0.83 m.
So “reach everything” needs a total length of roughly 0.92 m or more, and most designs use base_x = 0.2.
The closest target, (0.185, 0.112), is almost on top of the shoulder. Reaching it means folding the elbow to 150°. That brings the wrist to 2·l·sin15° ≈ 0.18 m from the shoulder for 0.35 m links, and the wrist link then folds the tip back. This works best with l1 ≈ l2 and l3 about 0.18–0.25 m.

Torque. The 1 kg payload dominates.

The payload alone gives about 9.81·L N·m, so roughly 9.3 N·m at L = 0.95 m.
The two motors add about 3.4·(2·l1 + l2) N·m.
The tube weighs about 0.62 kg/m at 40 mm width and about 0.79 kg/m at 50 mm, which adds 3–4 N·m.
Shorter arms are much lighter in torque but miss the far targets.

Sag. Joint compliance is the main source of deflection.

At the shoulder alone, roughly 14 N·m ÷ 5000 N·m/rad × 0.95 m ≈ 2.7 mm. The elbow and wrist add more.
Tube bending at 40 mm width is only about 0.7 mm, because EI ≈ 3.9 kN·m².
At 20 mm width, bending rises to about 6 mm, because EI ≈ 0.44 kN·m².
Above about 40 mm, extra width mainly adds mass and torque. Width is therefore a secondary lever, and length drives both torque and sag.

The 20 designs:

Baseline full-reach arm (0.95 m) with a balanced 40 mm tube.
Minimum-length full-reach (0.92 m), lighter 35 mm tube.
Full reach with margin (1.00 m) and a stiff 50 mm tube, so the far corner is reached reliably.
Baseline geometry with a thin 30 mm tube for lower torque, at the cost of sag.
Baseline geometry with a 60 mm tube for minimum bending sag.
Short-link full reach (0.92 m) with a longer wrist link for the near-shoulder fold.
Long upper arm for far reach, short forearm.
Equal l1 and l2 with a long wrist, so the folded tip can reach the near-shoulder points.
Compromise at 0.85 m: misses only the farthest few targets, with clearly lower torque.
Compromise at 0.78 m with a thin tube.
Compact 0.70 m arm: low torque, moderate miss rate.
Small 0.60 m arm: covers the near cluster only.
Lightest and lowest-torque extreme at 0.50 m with a 20 mm tube.
Compact 0.70 m arm with a stiff 50 mm tube for low sag.
0.85 m arm with a stiff tube: a low-sag compromise.
0.85 m with a long upper arm and short wrist, which lowers motor torque.
Minimum full-reach length with a 45 mm tube: a balanced stiffness/torque point.
1.00 m arm with the shoulder slightly back for extra joint-angle margin.
Long wrist link (0.93 m) for more dexterity at the low and near targets.
Maximum reach (1.05 m) with base_x = 0.1, a robustness extreme.
json
{"designs": [
{"l1": 0.40, "l2": 0.35, "l3": 0.20, "width": 0.040, "base_x": 0.20, "rationale": "Baseline full-reach arm (0.95 m), balanced 40 mm tube"},
{"l1": 0.38, "l2": 0.36, "l3": 0.18, "width": 0.035, "base_x": 0.20, "rationale": "Minimum-length full reach (0.92 m), lighter tube"},
{"l1": 0.42, "l2": 0.38, "l3": 0.20, "width": 0.050, "base_x": 0.20, "rationale": "Full reach with margin, stiff 50 mm tube"},
{"l1": 0.40, "l2": 0.35, "l3": 0.20, "width": 0.030, "base_x": 0.20, "rationale": "Baseline geometry, thin tube for lower torque"},
{"l1": 0.40, "l2": 0.35, "l3": 0.20, "width": 0.060, "base_x": 0.20, "rationale": "Baseline geometry, wide tube for minimum bending sag"},
{"l1": 0.36, "l2": 0.34, "l3": 0.22, "width": 0.040, "base_x": 0.20, "rationale": "Short-link full reach, longer wrist for near-shoulder fold"},
{"l1": 0.45, "l2": 0.30, "l3": 0.20, "width": 0.040, "base_x": 0.20, "rationale": "Long upper arm for far reach"},
{"l1": 0.35, "l2": 0.35, "l3": 0.25, "width": 0.040, "base_x": 0.20, "rationale": "Equal l1/l2 with long wrist to reach near-shoulder points"},
{"l1": 0.35, "l2": 0.30, "l3": 0.20, "width": 0.035, "base_x": 0.20, "rationale": "0.85 m compromise: misses farthest few, lower torque"},
{"l1": 0.32, "l2": 0.28, "l3": 0.18, "width": 0.030, "base_x": 0.20, "rationale": "0.78 m compromise, thin tube"},
{"l1": 0.30, "l2": 0.25, "l3": 0.15, "width": 0.030, "base_x": 0.20, "rationale": "Compact 0.70 m low-torque arm"},
{"l1": 0.25, "l2": 0.22, "l3": 0.13, "width": 0.025, "base_x": 0.20, "rationale": "Small 0.60 m arm, near cluster only"},
{"l1": 0.20, "l2": 0.18, "l3": 0.12, "width": 0.020, "base_x": 0.20, "rationale": "Lightest, lowest-torque extreme"},
{"l1": 0.30, "l2": 0.25, "l3": 0.15, "width": 0.050, "base_x": 0.20, "rationale": "Compact and stiff, low sag"},
{"l1": 0.35, "l2": 0.30, "l3": 0.20, "width": 0.050, "base_x": 0.20, "rationale": "0.85 m low-sag compromise"},
{"l1": 0.40, "l2": 0.30, "l3": 0.15, "width": 0.045, "base_x": 0.20, "rationale": "Long upper arm, short wrist lowers motor torque"},
{"l1": 0.38, "l2": 0.34, "l3": 0.20, "width": 0.045, "base_x": 0.20, "rationale": "Minimum full-reach length, balanced stiffness"},
{"l1": 0.40, "l2": 0.36, "l3": 0.24, "width": 0.040, "base_x": 0.15, "rationale": "1.0 m arm, shoulder slightly back for angle margin"},
{"l1": 0.33, "l2": 0.30, "l3": 0.30, "width": 0.040, "base_x": 0.20, "rationale": "Long wrist for dexterity at low/near targets"},
{"l1": 0.45, "l2": 0.40, "l3": 0.20, "width": 0.050, "base_x": 0.10, "rationale": "Maximum reach robustness extreme"}
]}

