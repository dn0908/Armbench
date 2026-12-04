Approach

Shoulder position. All 30 targets lie at x ≥ 0.15, so I put the shoulder at base_x = 0.20 in every design. That keeps the worst-case distance from the shoulder to any target as small as possible: 0.910 m, to (0.984, 0.562). It also sets the total arm length needed for full coverage to about 0.90 m, since the 1 cm tolerance takes off 1 cm.
The close target. From that shoulder, the nearest target, (0.185, 0.112), is only about 2 cm away. To reach it, the arm has to fold into a near-closed triangle above the shoulder. With the wrist bent its maximum 150°, the distance from elbow to tip is √(l2² + l3² − 1.732·l2·l3). That distance must be within about 3 cm of l1. In practice this means l3 ≤ ~0.46·L, with l1 and l2 roughly equal.
Link split. Within that fold rule, I make l1 and l2 short and l3 long. This moves the 0.35 kg motors toward the shoulder, which cuts shoulder torque by roughly 0.5–0.7 N·m compared with equal links.
Torque. Shoulder torque is mostly g × (1 kg × L), plus the motor moments and the tube weight. For L = 0.93 m it comes to about 13–16 N·m, depending on tube width.
Sag. Joint compliance (5000 N·m/rad per joint) contributes about 4–5 mm of sag at full length, and this dominates. Tube bending adds about 8 mm at 20 mm width, but under 0.5 mm at 45 mm or wider. Total sag is therefore lowest at a width of about 0.045–0.055 m. Narrower tubes trade sag for lower torque.
Partial-coverage designs. For the rest of the front, I shorten L so that it drops the farthest targets one group at a time. Sorted distances from the shoulder are 0.910, 0.829, 0.775, 0.763, 0.752, 0.738, 0.733, 0.713, 0.698, 0.691, 0.688, 0.626, 0.600, and so on. Torque and sag fall with roughly L and L² respectively.

Designs (estimated misses / approximate character)

L = 0.93, w = 0.020: full reach, lightest full-reach arm (about 12.9 N·m), but floppy (about 12 mm sag).
L = 0.93, w = 0.025: full reach, light, sag about 8 mm.
L = 0.93, w = 0.030: full reach, balanced, about 13.7 N·m and 6.5 mm.
L = 0.93, w = 0.035: full reach, good compromise, about 14 N·m and 5.5 mm.
L = 0.93, w = 0.040: full reach, stiffer.
L = 0.93, w = 0.050: full reach, near the minimum sag (about 5 mm), about 15 N·m.
L = 0.93, w = 0.060: full reach, stiffest tube; torque rises with little further sag benefit.
L = 0.92, w = 0.035: full reach with a thinner length margin, slightly lower torque and sag.
L = 0.84, w = 0.035: misses only the farthest target (3.3%).
L = 0.84, w = 0.025: same coverage as design 9, lighter.
L = 0.84, w = 0.050: same coverage as design 9, stiffer.
L = 0.78, w = 0.035: misses 2 targets (6.7%).
L = 0.76, w = 0.035: misses 3 targets (10%).
L = 0.73, w = 0.035: misses 5 targets (16.7%).
L = 0.705, w = 0.030: misses 7 targets (23%).
L = 0.69, w = 0.030: misses 8 targets (27%).
L = 0.69, w = 0.025: same coverage as design 16, lighter.
L = 0.62, w = 0.025: misses 11 targets (37%), low torque and low sag.
L = 0.545, w = 0.025: misses about 14 targets (47%), very light and stiff.
L = 0.30, w = 0.020: minimum-length extreme, lowest torque and sag; reaches only the 7 nearby targets.
json
{"designs": [
{"l1": 0.24, "l2": 0.27, "l3": 0.42, "width": 0.020, "base_x": 0.20, "rationale": "Full-reach (0.93 m) with thinnest tube: lowest torque among full-reach designs, highest sag"},
{"l1": 0.24, "l2": 0.27, "l3": 0.42, "width": 0.025, "base_x": 0.20, "rationale": "Full reach, light tube; bending sag roughly halved vs 20 mm"},
{"l1": 0.24, "l2": 0.27, "l3": 0.42, "width": 0.030, "base_x": 0.20, "rationale": "Full reach, balanced torque/sag"},
{"l1": 0.24, "l2": 0.27, "l3": 0.42, "width": 0.035, "base_x": 0.20, "rationale": "Full reach, knee of torque-vs-sag curve"},
{"l1": 0.24, "l2": 0.27, "l3": 0.42, "width": 0.040, "base_x": 0.20, "rationale": "Full reach, stiffer tube, joint compliance now dominates sag"},
{"l1": 0.24, "l2": 0.27, "l3": 0.42, "width": 0.050, "base_x": 0.20, "rationale": "Full reach near minimum total sag"},
{"l1": 0.24, "l2": 0.27, "l3": 0.42, "width": 0.060, "base_x": 0.20, "rationale": "Full reach, stiffest tube; extra mass trades torque for marginal sag change"},
{"l1": 0.24, "l2": 0.265, "l3": 0.415, "width": 0.035, "base_x": 0.20, "rationale": "Full reach with minimal 0.92 m length margin for slightly lower torque/sag"},
{"l1": 0.21, "l2": 0.25, "l3": 0.38, "width": 0.035, "base_x": 0.20, "rationale": "Drops only farthest target (0.984,0.562); big torque/sag saving"},
{"l1": 0.21, "l2": 0.25, "l3": 0.38, "width": 0.025, "base_x": 0.20, "rationale": "One-miss reach, light tube for low torque"},
{"l1": 0.21, "l2": 0.25, "l3": 0.38, "width": 0.050, "base_x": 0.20, "rationale": "One-miss reach, stiff tube for low sag"},
{"l1": 0.20, "l2": 0.23, "l3": 0.35, "width": 0.035, "base_x": 0.20, "rationale": "0.78 m: misses two farthest targets"},
{"l1": 0.19, "l2": 0.23, "l3": 0.34, "width": 0.035, "base_x": 0.20, "rationale": "0.76 m: misses three far targets"},
{"l1": 0.18, "l2": 0.22, "l3": 0.33, "width": 0.035, "base_x": 0.20, "rationale": "0.73 m: misses five far targets, compact"},
{"l1": 0.18, "l2": 0.21, "l3": 0.315, "width": 0.030, "base_x": 0.20, "rationale": "0.705 m: misses seven, lower torque"},
{"l1": 0.17, "l2": 0.21, "l3": 0.31, "width": 0.030, "base_x": 0.20, "rationale": "0.69 m: misses eight, light and stiff"},
{"l1": 0.17, "l2": 0.21, "l3": 0.31, "width": 0.025, "base_x": 0.20, "rationale": "0.69 m with thinner tube for lower torque"},
{"l1": 0.16, "l2": 0.18, "l3": 0.28, "width": 0.025, "base_x": 0.20, "rationale": "0.62 m: covers near/mid workspace, low torque and sag"},
{"l1": 0.14, "l2": 0.16, "l3": 0.245, "width": 0.025, "base_x": 0.20, "rationale": "0.545 m: about half coverage, very light and stiff"},
{"l1": 0.10, "l2": 0.10, "l3": 0.10, "width": 0.020, "base_x": 0.20, "rationale": "Minimum-length extreme: lowest torque and sag, reaches only nearby targets"}
]}
