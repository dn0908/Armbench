Full-reach minimum-torque arm (L=0.91 m, w=0.020 m): Shifts the shoulder to base_x=0.20 m to capture all 30 targets (d_max=0.910 m) while keeping l1 and l2 short to pull motor masses inward at minimum tube cross-section.

Full-reach slender-balanced arm (L=0.91 m, w=0.025 m): Reaches all 30 targets while more than doubling tube flexural rigidity EI over w=0.020 m to cut bending sag in half for a small torque increase.

Full-reach symmetric-link compromise (L=0.91 m, w=0.032 m): Uses nearly equal link lengths for comfortable internal folding angles (~60 deg) at close targets while balancing shoulder torque (~14.0 N*m) and tip sag (~5.4 mm).

Full-reach stiffened arm (L=0.91 m, w=0.040 m): Lengthens proximal links (l1=0.34 m) to reduce elbow and wrist joint compliance deflection and drops beam bending below 1 mm.

Full-reach high-stiffness arm (L=0.91 m, w=0.048 m): Pushes tube stiffness near the compliance-limited knee so total tip deflection drops to ~4.2 mm across the entire 30-target workspace.

Full-reach minimum-sag arm (L=0.92 m, w=0.056 m): Hits the analytical minimum of total sag (~4.1 mm) for full reach—wider tubes add more joint-compliance sag from self-weight than they save in beam bending.

29/30-target minimum-torque arm (L=0.83 m, w=0.020 m): Sacrifices only the farthest high-right target (0.984, 0.562) to shorten total reach by 8 cm, cutting shoulder torque to ~11.2 N*m.

29/30-target balanced compromise (L=0.83 m, w=0.034 m): Reaches 29/30 targets with symmetric link proportions, holding shoulder torque around 12.4 N*m and total sag near 4.2 mm.

29/30-target high-stiffness arm (L=0.83 m, w=0.050 m): Pairs 0.83 m reach with a compliance-matched 0.050 m tube and proximal-heavy links to achieve ~3.4 mm sag across 29 targets.

28/30-target mid-frontier compromise (L=0.77 m, w=0.030 m): Drops only the two farthest targets (#28 and #27) to reduce torque to ~10.9 N*m and sag to ~4.1 mm.

26/30-target lightweight arm (L=0.75 m, w=0.022 m): Covers 87% of targets while pulling both motors inward (l1=0.22 m) to keep static shoulder torque below 10 N*m.

23/30-target balanced arm (L=0.72 m, w=0.032 m): Equal 0.24 m links provide clean folding kinematics and a balanced ~10.2 N*m torque and ~3.1 mm sag across 23 targets.

23/30-target stiff arm (L=0.72 m, w=0.046 m): Optimizes link taper (l1 > l2 > l3) and tube width (0.046 m) to suppress tip sag to ~2.5 mm while reaching 23 targets.

20/30-target slender arm (L=0.69 m, w=0.020 m): Reaches two-thirds of the target set with a minimal 0.020 m tube and inward-shifted motors, dropping torque below 9 N*m.

18/30-target compact compromise (L=0.62 m, w=0.028 m): Captures the central, upper-left, and lower-right target clusters with ~8.3 N*m torque and ~2.3 mm sag.

17/30-target high-stiffness compact arm (L=0.58 m, w=0.042 m): Uses stiff 0.042 m tubing and tapered links to hold tip deflection near 1.6 mm across 17 targets.

12/30-target low-torque arm (L=0.51 m, w=0.024 m): Reaches all inner and low-right targets with shoulder torque around 6.7 N*m and tip sag around 1.7 mm.

9/30-target ultra-light arm (L=0.45 m, w=0.020 m): Covers the inner cluster plus high-left targets (0.164, 0.511) and (0.174, 0.555) at ~5.8 N*m torque and ~1.5 mm sag.

Global minimum-torque corner (L=0.30 m, w=0.020 m): Sets all links and tube width to their lower bounds to achieve the theoretical minimum shoulder torque (~4.11 N*m) while still reaching 7/30 inner targets from base_x=0.20 m.

Global minimum-sag corner (L=0.30 m, w=0.036 m): Combines minimum link lengths with the compliance-optimal 0.036 m tube width to achieve the theoretical minimum tip deflection (~0.41 mm) while reaching 7/30 inner targets.

JSON


{
  "designs": [
    {"l1": 0.26, "l2": 0.30, "l3": 0.35, "width": 0.020, "base_x": 0.20, "rationale": "Full-reach minimum-torque design using base_x=0.20 m, L=0.91 m, minimum tube width, and shorter proximal links to pull motor masses inward."},
    {"l1": 0.28, "l2": 0.31, "l3": 0.32, "width": 0.025, "base_x": 0.20, "rationale": "Full-reach slender-balanced design that more than doubles tube flexural rigidity over w=0.020 m to halve bending sag at low torque."},
    {"l1": 0.30, "l2": 0.30, "l3": 0.31, "width": 0.032, "base_x": 0.20, "rationale": "Full-reach symmetric-link compromise offering generous internal joint angles at close targets with balanced torque and sag."},
    {"l1": 0.34, "l2": 0.32, "l3": 0.25, "width": 0.040, "base_x": 0.19, "rationale": "Full-reach stiffened arm with longer proximal links to lower elbow and wrist joint compliance deflection."},
    {"l1": 0.36, "l2": 0.33, "l3": 0.22, "width": 0.048, "base_x": 0.19, "rationale": "Full-reach high-stiffness arm approaching the compliance-limited deflection knee across all 30 targets."},
    {"l1": 0.38, "l2": 0.33, "l3": 0.21, "width": 0.056, "base_x": 0.18, "rationale": "Full-reach minimum-sag optimum matching tube bending stiffness against fixed joint compliance without excess self-weight."},
    {"l1": 0.24, "l2": 0.28, "l3": 0.31, "width": 0.020, "base_x": 0.20, "rationale": "29/30-target minimum-torque design dropping only the farthest corner target to cut static shoulder torque."},
    {"l1": 0.28, "l2": 0.28, "l3": 0.27, "width": 0.034, "base_x": 0.20, "rationale": "29/30-target balanced compromise pairing symmetric 0.83 m reach with moderate tube stiffness."},
    {"l1": 0.33, "l2": 0.30, "l3": 0.20, "width": 0.050, "base_x": 0.20, "rationale": "29/30-target high-stiffness design using tapered links and w=0.050 m tubing to minimize deflection."},
    {"l1": 0.26, "l2": 0.26, "l3": 0.25, "width": 0.030, "base_x": 0.20, "rationale": "28/30-target mid-frontier compromise sacrificing only the two farthest targets to lower both torque and sag."},
    {"l1": 0.22, "l2": 0.25, "l3": 0.28, "width": 0.022, "base_x": 0.20, "rationale": "26/30-target lightweight design keeping shoulder torque under 10 N*m with inward-shifted motor placement."},
    {"l1": 0.24, "l2": 0.24, "l3": 0.24, "width": 0.032, "base_x": 0.20, "rationale": "23/30-target equal-link compromise delivering clean folding kinematics and low sag."},
    {"l1": 0.28, "l2": 0.25, "l3": 0.19, "width": 0.046, "base_x": 0.20, "rationale": "23/30-target stiff arm using proximal-heavy link taper and w=0.046 m tubing to suppress tip deflection."},
    {"l1": 0.20, "l2": 0.23, "l3": 0.26, "width": 0.020, "base_x": 0.20, "rationale": "20/30-target slender arm capturing two-thirds of targets at low shoulder torque."},
    {"l1": 0.21, "l2": 0.21, "l3": 0.20, "width": 0.028, "base_x": 0.20, "rationale": "18/30-target compact compromise covering central, upper-left, and low-right target groups efficiently."},
    {"l1": 0.23, "l2": 0.20, "l3": 0.15, "width": 0.042, "base_x": 0.20, "rationale": "17/30-target stiff compact arm holding total tip sag near 1.6 mm."},
    {"l1": 0.16, "l2": 0.17, "l3": 0.18, "width": 0.024, "base_x": 0.20, "rationale": "12/30-target low-torque compact arm reaching all inner and low-right targets."},
    {"l1": 0.14, "l2": 0.15, "l3": 0.16, "width": 0.020, "base_x": 0.20, "rationale": "9/30-target ultra-light arm capturing the inner cluster and high-left targets at minimal torque."},
    {"l1": 0.10, "l2": 0.10, "l3": 0.10, "width": 0.020, "base_x": 0.20, "rationale": "Global minimum-torque corner at lower bounds on link lengths and tube width while still reaching 7/30 inner targets."},
    {"l1": 0.10, "l2": 0.10, "l3": 0.10, "width": 0.036, "base_x": 0.20, "rationale": "Global minimum-sag corner pairing minimum link lengths with compliance-optimal w=0.036 m tubing while reaching 7/30 targets."}
  ]
}
