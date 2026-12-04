Design reasoning

Reach geometry. Moving the shoulder forward to base_x = 0.20 brings every target closer, so I use it for almost every design. From (0.20, 0.10), the farthest targets are:

Target	Distance from shoulder
(0.984, 0.562)	0.91 m
(0.998, 0.326)	0.83 m
(0.770, 0.625)	0.775 m
(0.945, 0.263)	0.76 m
(0.879, 0.424)	0.75 m
Next several targets	0.70–0.74 m

The nearest targets, such as (0.185, 0.112) and (0.152, 0.239), sit right beside or behind the shoulder. The arm reaches them by folding back, which the shoulder range up to 190° and the ±150° elbow and wrist limits allow. So the total length L = l1 + l2 + l3 sets reach_miss:

L ≈ 0.93–0.95 m reaches all 30 targets.
L ≈ 0.85 m misses 1 target.
L ≈ 0.79 m misses 2.
L ≈ 0.76 m misses about 4.
L ≈ 0.72 m misses about 7.

Torque. At L ≈ 0.95 m, the payload alone gives about 9.3 N·m. The two motors add about 3–3.5 N·m, and the tubes add about 2–3 N·m at 40 mm width. The motor share drops when l1 and l2 are short and l3 is long, because the motors then sit closer to the shoulder. Tube mass is roughly 0.30 kg/m at 20 mm width, 0.62 kg/m at 40 mm and 1.27 kg/m at 80 mm, so width costs a few N·m at most.

Sag. The shoulder joint’s compliance alone gives about 3 mm of tip deflection. Tube bending over 0.95 m is about 6 mm at 20 mm width, about 0.7 mm at 40 mm and negligible at 60 mm or more. Widths of 35–45 mm are the sweet spot; wider tubes buy little extra stiffness for their weight.

The 20 designs
Balanced full-reach baseline (L = 0.95).
Even link split; full reach with good dexterity near the shoulder.
Motors pulled inward with a long l3 to cut torque; still full reach.
Short l1 and l2 with a near-maximum l3, minimising motor torque at full reach.
Light 30 mm tube at full reach; low torque, moderate sag.
50 mm tube at full reach, aimed at low sag.
60 mm tube at full reach; very low bending sag.
Stiffest full-reach option (80 mm tube); highest torque.
Lightest full-reach option (25 mm tube); sag driven by bending.
L = 0.85, dropping only the farthest target, for a notable torque cut.
L = 0.79, missing 2 targets; good compromise.
L = 0.76, missing about 4; lower torque again.
L = 0.72, missing about 7, with a light tube.
L = 0.64; low torque and low sag, with roughly half the targets missed.
L = 0.53; very low torque, reaching mainly the near cluster.
Minimum-size extreme (L = 0.30); lowest torque and sag.
L = 0.80 with a stiff 45 mm tube; low sag at modest reach loss.
Short inner links and a long l3 (L = 0.85), keeping the motors near the shoulder.
Full reach with extra margin at base_x = 0.15, a robustness check.
Small light arm (L = 0.45) filling the low-torque end of the front.
json
{"designs": [
{"l1": 0.40, "l2": 0.30, "l3": 0.25, "width": 0.04, "base_x": 0.20, "rationale": "Balanced full-reach baseline, L=0.95 covers farthest target at 0.91 m"},
{"l1": 0.35, "l2": 0.30, "l3": 0.30, "width": 0.04, "base_x": 0.20, "rationale": "Even split full reach, good folding dexterity for near-shoulder targets"},
{"l1": 0.30, "l2": 0.30, "l3": 0.35, "width": 0.035, "base_x": 0.20, "rationale": "Motors pulled inward via longer l3 to cut shoulder torque at full reach"},
{"l1": 0.25, "l2": 0.25, "l3": 0.45, "width": 0.035, "base_x": 0.20, "rationale": "Short inner links, long l3: minimal motor lever arms at full reach"},
{"l1": 0.30, "l2": 0.30, "l3": 0.34, "width": 0.03, "base_x": 0.20, "rationale": "Light 30 mm tube full reach, low torque with moderate sag"},
{"l1": 0.35, "l2": 0.32, "l3": 0.28, "width": 0.05, "base_x": 0.20, "rationale": "50 mm tube full reach, low-sag compromise"},
{"l1": 0.40, "l2": 0.30, "l3": 0.25, "width": 0.06, "base_x": 0.20, "rationale": "60 mm tube full reach, very small bending sag"},
{"l1": 0.40, "l2": 0.35, "l3": 0.20, "width": 0.08, "base_x": 0.20, "rationale": "Stiffest full-reach option, sag mostly joint compliance, highest torque"},
{"l1": 0.30, "l2": 0.30, "l3": 0.34, "width": 0.025, "base_x": 0.20, "rationale": "Lightest full-reach option, bending-dominated sag"},
{"l1": 0.30, "l2": 0.28, "l3": 0.27, "width": 0.035, "base_x": 0.20, "rationale": "L=0.85 drops only the 0.91 m target for a notable torque cut"},
{"l1": 0.28, "l2": 0.27, "l3": 0.24, "width": 0.035, "base_x": 0.20, "rationale": "L=0.79 misses 2 targets, good compromise"},
{"l1": 0.26, "l2": 0.26, "l3": 0.24, "width": 0.035, "base_x": 0.20, "rationale": "L=0.76 misses about 4, lower torque again"},
{"l1": 0.25, "l2": 0.25, "l3": 0.22, "width": 0.03, "base_x": 0.20, "rationale": "L=0.72 misses about 7, light tube"},
{"l1": 0.22, "l2": 0.22, "l3": 0.20, "width": 0.03, "base_x": 0.20, "rationale": "L=0.64 low torque and sag, misses roughly half"},
{"l1": 0.20, "l2": 0.18, "l3": 0.15, "width": 0.025, "base_x": 0.20, "rationale": "L=0.53 very low torque, near cluster only"},
{"l1": 0.10, "l2": 0.10, "l3": 0.10, "width": 0.02, "base_x": 0.20, "rationale": "Minimum-size extreme, lowest torque and sag"},
{"l1": 0.25, "l2": 0.25, "l3": 0.30, "width": 0.045, "base_x": 0.20, "rationale": "L=0.80 stiff 45 mm tube, low sag with modest reach loss"},
{"l1": 0.20, "l2": 0.20, "l3": 0.45, "width": 0.04, "base_x": 0.20, "rationale": "L=0.85 with motors near shoulder via long l3"},
{"l1": 0.32, "l2": 0.32, "l3": 0.32, "width": 0.04, "base_x": 0.15, "rationale": "Full reach with margin (0.95 m needed from x=0.15), robustness check"},
{"l1": 0.15, "l2": 0.15, "l3": 0.15, "width": 0.02, "base_x": 0.20, "rationale": "Small light arm L=0.45, fills low-torque end of the front"}
]}
