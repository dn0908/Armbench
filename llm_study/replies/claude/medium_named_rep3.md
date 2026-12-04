Planar Arm Design: 25 Pareto Candidates
Key reasoning

Geometry

The farthest targets are (0.984, 0.562) and (0.998, 0.326). From a shoulder at base_x = 0.20, these are about 0.91 m and 0.83 m away. Moving the shoulder forward to 0.20 is therefore the cheapest way to cut the total length needed.
Near targets such as (0.185, 0.112) and (0.152, 0.239) sit almost on top of the shoulder. Reaching them needs a fold-back. The ±150° joint limits mean two equal links can only fold to about 0.52·L, so unequal lengths or more links help.
Targets behind the obstacle, such as (0.703, 0.055), (0.700, 0.060) and (0.733, 0.177), need an over-the-top path: up past z = 0.35, then down. That takes at least 3 links, and 4 to 5 links handle it comfortably.
(0.476, 0.122) lies inside the box, so every design misses it. The best possible reach_miss is 1/30.

Torque

Shoulder torque is dominated by the payload term, roughly 9.81·L_total.
Tubes are light: about 0.65 kg/m at 40 mm width and 1.3 kg/m at 80 mm.
Each extra motor adds 0.35 kg times its lever arm.
So total length is the main torque driver, and extra links cost roughly 1 to 3 N·m each.

Sag

Joint compliance is about Σ(τ_j / 5000)·d_j. For a 1 m arm this gives a few mm and is usually the dominant term.
Tube bending matters for narrow tubes. At 40 mm width, EI ≈ 4 kN·m², which gives about 0.8 mm over 1 m. At 80 mm width, EI ≈ 44 kN·m², which makes bending negligible.
Wide tubes at the root, tapering toward the tip, give the best stiffness for the mass.

Front strategy

Full-reach 4–5 link arms with total length about 0.9–1.0 m.
Mid-length 3-link arms that trade away the farthest targets.
Short 2-link arms that give very low torque and sag but miss most targets.
Width variants at each length, to spread designs along the sag/torque trade-off.
Designs
5 links, 1.02 m, stiff taper: maximum reach including behind the obstacle.
Same geometry as #1 with light tubes: less torque, slightly more sag.
4 links, 1.00 m, stiff: full reach with one fewer motor.
4 links, 0.95 m, moderate tubes: near-full reach at lower torque.
4 links, 0.92 m, maximum-width tubes: minimum sag for a near-full-reach arm.
4 links, 0.90 m, light tubes: drops the farthest corner target to save torque.
3 links, 0.95 m: reaches far targets but has limited over-obstacle dexterity.
3 links, 0.90 m: balanced 3-link arm.
3 links, 0.83 m: gives up the far-upper targets for lower torque.
3 links, 0.78 m, light: mid-front compromise.
3 links, 0.98 m, very stiff, shoulder at 0.15: reach plus low bending sag.
3 links, 0.73 m: covers the near and mid workspace cheaply.
2 links, 0.80 m, stiff: long reach with only one motor, but poor over-obstacle access.
2 links, 0.75 m: slightly cheaper long 2-link arm.
2 links, 0.65 m: mid-reach, low motor count.
2 links, 0.55 m: low torque, still covers the near cluster.
2 links, 0.45 m: near targets only, low torque.
2 links, 0.25 m, thin: very low torque and sag, mostly misses.
2 links, 0.16 m, minimum everything: anchors the torque and sag extremes.
2 links, 0.38 m, wide tubes: near-zero sag at low torque.
4 links, 1.00 m, long stiff root: full reach with a stiff base.
5 links, 0.98 m, shoulder at 0.20: extra dexterity at a slightly shorter length.
3 links, 1.00 m, shoulder at 0.10: covers the near-shoulder targets better.
4 links, 0.85 m, compact: good obstacle wrapping at moderate torque.
3 links, 0.60 m, light: low-cost mid-near coverage.
json
{"designs": [
{"n_links": 5, "lengths": [0.30, 0.25, 0.20, 0.15, 0.12], "widths": [0.07, 0.06, 0.05, 0.04, 0.03], "base_x": 0.15, "rationale": "5 links 1.02 m stiff taper: max reach incl. behind obstacle"},
{"n_links": 5, "lengths": [0.30, 0.25, 0.20, 0.15, 0.12], "widths": [0.05, 0.045, 0.04, 0.035, 0.03], "base_x": 0.15, "rationale": "Same geometry, light tubes: less torque, more sag"},
{"n_links": 4, "lengths": [0.35, 0.30, 0.20, 0.15], "widths": [0.07, 0.06, 0.05, 0.04], "base_x": 0.18, "rationale": "4 links 1.00 m stiff: full reach, one fewer motor"},
{"n_links": 4, "lengths": [0.35, 0.28, 0.20, 0.12], "widths": [0.06, 0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "4 links 0.95 m: near-full reach, lower torque"},
{"n_links": 4, "lengths": [0.32, 0.28, 0.22, 0.10], "widths": [0.08, 0.07, 0.06, 0.05], "base_x": 0.20, "rationale": "4 links 0.92 m max-width tubes: minimum sag for near-full reach"},
{"n_links": 4, "lengths": [0.30, 0.25, 0.20, 0.15], "widths": [0.05, 0.04, 0.035, 0.03], "base_x": 0.20, "rationale": "4 links 0.90 m light: trades farthest corner for torque"},
{"n_links": 3, "lengths": [0.40, 0.35, 0.20], "widths": [0.07, 0.06, 0.04], "base_x": 0.20, "rationale": "3 links 0.95 m: far reach, limited obstacle dexterity"},
{"n_links": 3, "lengths": [0.40, 0.30, 0.20], "widths": [0.06, 0.05, 0.04], "base_x": 0.20, "rationale": "3 links 0.90 m balanced"},
{"n_links": 3, "lengths": [0.38, 0.30, 0.15], "widths": [0.06, 0.05, 0.035], "base_x": 0.20, "rationale": "3 links 0.83 m: drops far-upper targets"},
{"n_links": 3, "lengths": [0.35, 0.28, 0.15], "widths": [0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "3 links 0.78 m light mid-front compromise"},
{"n_links": 3, "lengths": [0.40, 0.40, 0.18], "widths": [0.08, 0.07, 0.05], "base_x": 0.15, "rationale": "3 links 0.98 m very stiff: reach with low bending"},
{"n_links": 3, "lengths": [0.30, 0.25, 0.18], "widths": [0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "3 links 0.73 m: near/mid workspace cheaply"},
{"n_links": 2, "lengths": [0.40, 0.40], "widths": [0.07, 0.05], "base_x": 0.20, "rationale": "2 links 0.80 m stiff: long reach, one motor, poor obstacle access"},
{"n_links": 2, "lengths": [0.40, 0.35], "widths": [0.06, 0.045], "base_x": 0.20, "rationale": "2 links 0.75 m cheaper long arm"},
{"n_links": 2, "lengths": [0.35, 0.30], "widths": [0.05, 0.04], "base_x": 0.20, "rationale": "2 links 0.65 m mid reach"},
{"n_links": 2, "lengths": [0.30, 0.25], "widths": [0.04, 0.03], "base_x": 0.20, "rationale": "2 links 0.55 m low torque, near cluster"},
{"n_links": 2, "lengths": [0.25, 0.20], "widths": [0.035, 0.025], "base_x": 0.20, "rationale": "2 links 0.45 m near targets only"},
{"n_links": 2, "lengths": [0.15, 0.10], "widths": [0.03, 0.02], "base_x": 0.20, "rationale": "2 links 0.25 m very low torque/sag"},
{"n_links": 2, "lengths": [0.08, 0.08], "widths": [0.02, 0.02], "base_x": 0.20, "rationale": "Minimum everything: torque/sag extreme anchor"},
{"n_links": 2, "lengths": [0.20, 0.18], "widths": [0.08, 0.06], "base_x": 0.20, "rationale": "2 links 0.38 m wide tubes: near-zero sag"},
{"n_links": 4, "lengths": [0.40, 0.30, 0.20, 0.10], "widths": [0.08, 0.06, 0.05, 0.04], "base_x": 0.20, "rationale": "4 links 1.00 m long stiff root: full reach"},
{"n_links": 5, "lengths": [0.28, 0.24, 0.20, 0.16, 0.10], "widths": [0.06, 0.05, 0.045, 0.04, 0.03], "base_x": 0.20, "rationale": "5 links 0.98 m forward base: dexterity at shorter length"},
{"n_links": 3, "lengths": [0.40, 0.35, 0.25], "widths": [0.08, 0.06, 0.05], "base_x": 0.10, "rationale": "3 links 1.00 m base 0.10: better near-shoulder coverage"},
{"n_links": 4, "lengths": [0.28, 0.25, 0.20, 0.12], "widths": [0.06, 0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "4 links 0.85 m compact obstacle-wrapping"},
{"n_links": 3, "lengths": [0.25, 0.20, 0.15], "widths": [0.04, 0.035, 0.03], "base_x": 0.15, "rationale": "3 links 0.60 m light: low-cost mid-near coverage"}
]}
