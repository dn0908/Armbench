Engineering reasoning

Geometry. I place the shoulder as far forward as allowed (base_x = 0.20). This shortens the reach to the far targets. The worst cases are (0.984, 0.562) at about 0.91 m and (0.998, 0.326) at about 0.83 m.

Target inside the obstacle. (0.476, 0.122) lies inside the box, so the best possible reach_miss is 1/30.
Targets behind the obstacle. These are (0.70, 0.06), (0.703, 0.055), (0.733, 0.177), (0.673, 0.249) and (0.884, 0.174). Reaching them requires the arm to wrap over the top of the box: link 1 rises to about (0.44, 0.40), link 2 crosses above z = 0.35, and link 3 drops down. A 2-link arm cannot do this. Its elbow lands inside the box or its links clip the corner at (0.45, 0.35). So at least 3 links are needed.
Targets close to the shoulder. (0.185, 0.112) is only about 2 cm from the shoulder, and (0.256, 0.183) is about 10 cm. A 2-link arm with ±150° joints has a minimum reach of roughly 0.52 × L, so it misses them. A 3-link arm can fold into a triangle and reach them. For links of 0.38/0.30/0.27 m, the joint turns are 135° and 97°, which are within limits.
Reach limit for 2 links. A 2-link arm reaches at most 0.80 m, so it always misses the two farthest targets. In practice it misses about 15 targets but saves about 5 N·m of torque. That makes it a valid low-torque segment of the front.

Torque. Torque is dominated by the payload times total length (about 9.8 N·m per metre of arm), plus motor weights at their lever arms. Tube mass is small, about 0.3–1.3 kg/m across the width range. Each extra link adds a 0.35 kg motor, so 4- and 5-link arms cost about 1.5–3 N·m extra for little coverage gain. I include only a few.

Sag. For a full-reach 3-link arm, joint compliance contributes about 3–4 mm, mostly from the shoulder (about 15 N·m ÷ 5000 N·m/rad × 0.95 m). Tube bending adds about 0.7 mm at 40 mm width, but about 6 mm at 20 mm width. So tapered tubes of 40–60 mm at the root and 25–35 mm at the tip are the sweet spot. Width variants trace out the torque-versus-sag trade at full coverage.

Front structure.

Full coverage with 3 links at about 0.92–0.95 m total, with varied tapers: about 1/30 miss and 15 N·m.
Progressively shorter 3-link arms that drop the far targets.
2-link arms from 0.80 m down to 0.18 m, for minimum torque and sag.
Designs (one-line rationale each)
3-link, 0.38/0.30/0.27 m, moderate taper: baseline full coverage, wraps over the box and folds to near targets.
Same lengths, lighter tubes: less torque, slightly more bending sag.
Same lengths, stiffer tubes: least sag at full coverage, more torque.
0.36/0.32/0.27 m: alternative split giving a better over-the-box posture.
Long root link of 0.40 m: more vertical clearance over the obstacle.
0.92 m total: minimum length for full coverage, low torque, tight margins.
4-link, 0.94 m: extra dexterity for the behind-obstacle targets.
4-link, alternative taper and split.
5-link: maximum dexterity hedge, highest motor torque.
3-link, 0.86 m: gives up (0.984, 0.562) for lower torque.
3-link, 0.82 m: also gives up (0.998, 0.326).
3-link, 0.77 m: drops the farthest right-side cluster.
3-link, 0.70 m: mid-front, about 8–10 misses.
3-link, 0.62 m: low torque, keeps the near-field targets.
3-link, 0.52 m: near-field specialist.
2-link, 0.40/0.40 m: best 2-link coverage, about 15 misses, about 10 N·m.
2-link, 0.40/0.36 m, lighter.
2-link, 0.68 m total.
2-link, 0.58 m total.
2-link, 0.47 m total.
2-link, 0.34 m: very low torque.
2-link at minimum lengths and widths: torque and sag minimum anchor.
2-link, 0.40/0.40 m with stiff tubes: lowest sag at that reach.
2-link with base_x = 0: shoulder shifted back to fold onto the near-field targets.
3-link full reach with thin tubes: lowest-torque full-coverage point, accepts more sag.
json
{"designs": [
{"n_links": 3, "lengths": [0.38, 0.30, 0.27], "widths": [0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "Baseline full coverage: wraps over obstacle, folds to near targets, balanced taper"},
{"n_links": 3, "lengths": [0.38, 0.30, 0.27], "widths": [0.04, 0.032, 0.025], "base_x": 0.20, "rationale": "Full coverage, lighter tubes for lower torque at slight sag cost"},
{"n_links": 3, "lengths": [0.38, 0.30, 0.27], "widths": [0.06, 0.045, 0.035], "base_x": 0.20, "rationale": "Full coverage, stiffer tubes to minimise bending sag"},
{"n_links": 3, "lengths": [0.36, 0.32, 0.27], "widths": [0.045, 0.035, 0.025], "base_x": 0.20, "rationale": "Full coverage with longer middle link for over-box bridging"},
{"n_links": 3, "lengths": [0.40, 0.30, 0.25], "widths": [0.055, 0.04, 0.03], "base_x": 0.20, "rationale": "Long root link raises elbow well above obstacle top"},
{"n_links": 3, "lengths": [0.37, 0.31, 0.24], "widths": [0.05, 0.035, 0.025], "base_x": 0.20, "rationale": "Minimum total length (0.92 m) that still reaches the farthest target"},
{"n_links": 4, "lengths": [0.33, 0.26, 0.20, 0.15], "widths": [0.05, 0.04, 0.03, 0.025], "base_x": 0.20, "rationale": "4-link dexterity for behind-obstacle low targets with margin"},
{"n_links": 4, "lengths": [0.30, 0.26, 0.22, 0.16], "widths": [0.045, 0.035, 0.03, 0.02], "base_x": 0.20, "rationale": "4-link alternative split, lighter taper"},
{"n_links": 5, "lengths": [0.26, 0.22, 0.19, 0.16, 0.13], "widths": [0.05, 0.045, 0.035, 0.03, 0.025], "base_x": 0.20, "rationale": "5-link hedge for maximum reachability around obstacle"},
{"n_links": 3, "lengths": [0.36, 0.28, 0.22], "widths": [0.045, 0.035, 0.025], "base_x": 0.20, "rationale": "Drops the farthest high target for lower torque and sag"},
{"n_links": 3, "lengths": [0.34, 0.27, 0.21], "widths": [0.045, 0.035, 0.025], "base_x": 0.20, "rationale": "0.82 m reach: loses the two farthest targets, keeps most others"},
{"n_links": 3, "lengths": [0.32, 0.25, 0.20], "widths": [0.04, 0.03, 0.025], "base_x": 0.20, "rationale": "0.77 m reach, mid-high coverage at reduced torque"},
{"n_links": 3, "lengths": [0.30, 0.22, 0.18], "widths": [0.04, 0.03, 0.02], "base_x": 0.20, "rationale": "0.70 m mid-front compromise"},
{"n_links": 3, "lengths": [0.26, 0.20, 0.16], "widths": [0.035, 0.028, 0.02], "base_x": 0.20, "rationale": "Low torque, keeps near-field and mid targets"},
{"n_links": 3, "lengths": [0.22, 0.16, 0.14], "widths": [0.035, 0.025, 0.02], "base_x": 0.20, "rationale": "Near-field specialist with foldable 3-link chain"},
{"n_links": 2, "lengths": [0.40, 0.40], "widths": [0.05, 0.035], "base_x": 0.20, "rationale": "Best 2-link coverage, saves a motor and about 5 N*m"},
{"n_links": 2, "lengths": [0.40, 0.36], "widths": [0.045, 0.03], "base_x": 0.20, "rationale": "Slightly shorter, lighter 2-link"},
{"n_links": 2, "lengths": [0.36, 0.32], "widths": [0.04, 0.03], "base_x": 0.20, "rationale": "2-link, 0.68 m reach"},
{"n_links": 2, "lengths": [0.30, 0.28], "widths": [0.04, 0.028], "base_x": 0.20, "rationale": "2-link, 0.58 m, lower torque"},
{"n_links": 2, "lengths": [0.25, 0.22], "widths": [0.035, 0.025], "base_x": 0.20, "rationale": "2-link, 0.47 m, low torque and sag"},
{"n_links": 2, "lengths": [0.18, 0.16], "widths": [0.03, 0.02], "base_x": 0.20, "rationale": "Very low torque short arm"},
{"n_links": 2, "lengths": [0.10, 0.08], "widths": [0.025, 0.02], "base_x": 0.20, "rationale": "Minimum torque and sag anchor of the front"},
{"n_links": 2, "lengths": [0.40, 0.40], "widths": [0.06, 0.045], "base_x": 0.20, "rationale": "Max-reach 2-link with stiff tubes for lowest sag"},
{"n_links": 2, "lengths": [0.24, 0.22], "widths": [0.035, 0.025], "base_x": 0.00, "rationale": "Shoulder moved back so 2-link can reach near-field cluster"},
{"n_links": 3, "lengths": [0.38, 0.30, 0.27], "widths": [0.03, 0.025, 0.02], "base_x": 0.20, "rationale": "Lowest-torque full-coverage point, accepts higher bending sag"}
]}
