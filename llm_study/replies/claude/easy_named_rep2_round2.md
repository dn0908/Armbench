The results fit a simple model closely, and that model points to three changes: trim the total length to just past each reach threshold, shorten l1, and keep the arm able to fold back onto the target next to the shoulder. Torque and sag figures below are hand estimates, not simulation results.

What the results show

Torque model. Shoulder torque ≈ 9.81 × [L + 0.35·(2·l1 + l2) + m′·L²/2], where m′ is tube mass per metre. This reproduces design 16 (4.11 N·m) and design 1 (15.86 N·m) almost exactly. Shortening l1 cuts the motor term twice as fast as shortening l2.
Sag model. Shoulder joint compliance gives about torque/5000 × L, around 3 mm at full reach, and dominates. Lowering torque therefore lowers sag too. Tube bending only matters below about 35 mm width. Above about 55 mm, the extra weight costs more sag than the stiffness saves, which is why design 8 lost to design 7.
Reach thresholds. From the shoulder at (0.20, 0.10), the sorted target distances are 0.910, 0.829, 0.775, 0.763, 0.752, 0.738, 0.733, 0.713, 0.698, 0.691, 0.688, 0.626, 0.600, 0.576 m, and so on. With the 1 cm tolerance, L ≥ 0.90 reaches everything. My earlier designs used 0.95 m, about 5 cm more than needed. Each step down in miss count has a sharp threshold length, and this explains every miss count in the table.
The folding constraint behind designs 4 and 18. The target at (0.185, 0.112) sits only 0.019 m from the shoulder. To reach it, l1, l2 and l3 must close into a near-triangle with both elbow and wrist bends within 150°. That requires l1² ≥ l2² + l3² − 1.732·l2·l3, and the same rule with l1 and l3 swapped. Design 4 (0.25/0.25/0.45) needs a 154° wrist bend, so it fails. The cheapest shape that passes uses l1 ≈ 0.52–0.6 × l2 with l2 ≈ l3, about 0.22/0.39/0.39 of L, which also has the smallest motor lever arms.

Rationales

L = 0.905 m with the short-l1 split at 35 mm width: full reach with lower torque than any previous full-reach design (about 13.6 N·m).
Same geometry at 30 mm width: lighter, with moderate sag.
Same geometry at 25 mm width: the lowest-torque full-reach option.
Same geometry at 45 mm width: the low-sag sweet spot.
Same geometry at 55 mm width: about the minimum sag before added weight starts to raise it.
A gentler 0.25/0.32/0.335 split at 40 mm: a safer folding margin at full reach.
The most aggressive short l1 (0.19 m) at 40 mm: tests the folding limit for lower torque.
L = 0.825 m: misses only the 0.91 m target, at about 12.3 N·m.
The same 1-miss geometry at 45 mm width: lower sag.
L = 0.77 m: 2 misses, about 11.4 N·m, beating designs 11 and 17.
The same 2-miss geometry at 45 mm width: lower sag.
L = 0.758 m: 3 misses at 40 mm width.
L = 0.733 m: 5 misses, beating design 13.
L = 0.708 m: 7 misses at lower torque.
L = 0.683 m: 10 misses at about 9.75 N·m.
L = 0.62 m: 11 misses, beating design 14.
L = 0.57 m at 25 mm width: 13 misses.
L = 0.50 m: 18 misses at about 6.9 N·m.
L = 0.45 m with the short-l1 split: 21 misses at lower torque than design 20.
L = 0.41 m at minimum l1: 22 misses at about 5.5 N·m, filling the gap between designs 16 and 20.
json
{"designs": [
{"l1": 0.20, "l2": 0.35, "l3": 0.355, "width": 0.035, "base_x": 0.20, "rationale": "L=0.905 just past full-reach threshold, short l1 cuts motor moment, fold-feasible"},
{"l1": 0.20, "l2": 0.35, "l3": 0.355, "width": 0.030, "base_x": 0.20, "rationale": "Same full-reach geometry, 30 mm tube: lighter, moderate sag"},
{"l1": 0.20, "l2": 0.35, "l3": 0.355, "width": 0.025, "base_x": 0.20, "rationale": "Same geometry, 25 mm tube: lowest-torque full-reach option"},
{"l1": 0.20, "l2": 0.35, "l3": 0.355, "width": 0.045, "base_x": 0.20, "rationale": "Same geometry, 45 mm tube: low-sag sweet spot at full reach"},
{"l1": 0.20, "l2": 0.35, "l3": 0.355, "width": 0.055, "base_x": 0.20, "rationale": "Same geometry, 55 mm tube: near-minimum sag before weight dominates"},
{"l1": 0.25, "l2": 0.32, "l3": 0.335, "width": 0.040, "base_x": 0.20, "rationale": "Gentler split, safer fold margin for near-shoulder target, full reach"},
{"l1": 0.19, "l2": 0.355, "l3": 0.36, "width": 0.040, "base_x": 0.20, "rationale": "Most aggressive short l1 at full reach, tests folding limit for lower torque"},
{"l1": 0.19, "l2": 0.315, "l3": 0.32, "width": 0.035, "base_x": 0.20, "rationale": "L=0.825 misses only the 0.91 m target, about 12.3 Nm"},
{"l1": 0.19, "l2": 0.315, "l3": 0.32, "width": 0.045, "base_x": 0.20, "rationale": "Same 1-miss geometry, wider tube for lower sag"},
{"l1": 0.18, "l2": 0.295, "l3": 0.295, "width": 0.035, "base_x": 0.20, "rationale": "L=0.77, 2 misses, about 11.4 Nm, beats previous 2-miss designs"},
{"l1": 0.18, "l2": 0.295, "l3": 0.295, "width": 0.045, "base_x": 0.20, "rationale": "Same 2-miss geometry, stiffer tube for lower sag"},
{"l1": 0.18, "l2": 0.29, "l3": 0.288, "width": 0.040, "base_x": 0.20, "rationale": "L=0.758, 3 misses, cheaper than previous 3-miss design"},
{"l1": 0.17, "l2": 0.28, "l3": 0.283, "width": 0.035, "base_x": 0.20, "rationale": "L=0.733, 5 misses, beats previous 7-miss design"},
{"l1": 0.17, "l2": 0.27, "l3": 0.268, "width": 0.035, "base_x": 0.20, "rationale": "L=0.708, 7 misses at lower torque"},
{"l1": 0.16, "l2": 0.26, "l3": 0.263, "width": 0.030, "base_x": 0.20, "rationale": "L=0.683, 10 misses, about 9.75 Nm"},
{"l1": 0.15, "l2": 0.235, "l3": 0.235, "width": 0.030, "base_x": 0.20, "rationale": "L=0.62, 11 misses, beats previous 0.64 m design"},
{"l1": 0.14, "l2": 0.215, "l3": 0.215, "width": 0.025, "base_x": 0.20, "rationale": "L=0.57, 13 misses, light tube"},
{"l1": 0.12, "l2": 0.19, "l3": 0.19, "width": 0.025, "base_x": 0.20, "rationale": "L=0.50, 18 misses, about 6.9 Nm"},
{"l1": 0.11, "l2": 0.17, "l3": 0.17, "width": 0.020, "base_x": 0.20, "rationale": "L=0.45 with short-l1 split, 21 misses, below previous 0.45 m torque"},
{"l1": 0.10, "l2": 0.155, "l3": 0.155, "width": 0.020, "base_x": 0.20, "rationale": "L=0.41, 22 misses, about 5.5 Nm, fills gap near the minimum-size arm"}
]}
