Design reasoning

Reach. The farthest targets, (0.998, 0.326) and (0.984, 0.562), are about 0.83–0.91 m from a shoulder at base_x = 0.20. Moving the base fully forward is therefore almost always right. Full coverage needs a total length of roughly 0.95–1.1 m, so 2-link arms (at most 0.80 m) cannot reach the far targets.

Obstacle. The low targets behind the box, such as (0.70, 0.06), (0.733, 0.177) and (0.884, 0.174), need a specific path:

The first link climbs to about z ≈ 0.45 near x ≈ 0.45.
A middle link crosses above z = 0.35.
A last link of about 0.3–0.35 m drops down to the target.

This favours 3 or more links with a reasonably long distal link.

Near targets. The targets close to the shoulder, around (0.15–0.26, 0.11–0.25), need tight folding. The ±150° joint limit means a 2-link arm can’t fold below about 0.52·L of its link length. Arms with more links fold tighter.

Torque. Shoulder torque is roughly 9.81·L_total from the payload, plus tube weight, plus 0.35 kg per distal motor. Tube mass runs about 0.32 kg/m at 20 mm width and about 0.81 kg/m at 50 mm.

Sag. Joint compliance gives each joint a rotation of M/5000, multiplied by its distance to the tip. This is about 2 mm at the shoulder alone for a 1 m arm, and narrow tubes add bending on top of that. Wide, tapered tubes reduce sag at the cost of torque.

Front structure. The 25 designs span three groups:

Full-reach designs with stiff and light width variants.
Trimmed-reach designs.
Short, light arms that give up targets for minimal torque and sag.
Designs
3-link full reach, stiff taper: low miss, moderate sag.
3-link full reach, balanced widths.
3-link full reach, light tubes: lower torque, more sag.
3-link maximum length and width: highest reach margin, minimum sag among long arms.
4-link stiff: better dexterity over the obstacle.
4-link light: same dexterity, less mass.
4-link heavy and stiff, base slightly back.
5-link stiff: maximum folding and obstacle dexterity.
5-link light, about 1.0 m total.
3-link trimmed to 0.94 m: the farthest point is marginal, torque drops.
3-link 0.88 m: gives up the farthest targets for less torque.
3-link 0.80 m: mid-front compromise.
3-link 0.70 m: low torque, near and mid targets only.
2-link maximum length, medium widths: no distal motor stack, misses far and low-behind targets.
2-link long and light.
2-link medium length, light.
2-link short, minimum width: very low torque.
2-link long and very stiff: low sag for a 2-link.
Short 3-link: folds onto the near cluster, low torque.
4-link 0.95 m, medium taper.
4-link 0.80 m, light.
3-link with a long distal link to drop behind the obstacle.
3-link strongly tapered, stiff base: sag versus torque balance.
Tiny 2-link: reaches only the near cluster, with minimal torque and sag.
3-link extra-long (1.1 m) with base set back: large reach margin.
json
{"designs": [
{"n_links": 3, "lengths": [0.40, 0.33, 0.32], "widths": [0.06, 0.05, 0.04], "base_x": 0.20, "rationale": "Full reach 3-link, stiff taper"},
{"n_links": 3, "lengths": [0.40, 0.32, 0.30], "widths": [0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "Full reach 3-link, balanced widths"},
{"n_links": 3, "lengths": [0.38, 0.32, 0.30], "widths": [0.04, 0.03, 0.02], "base_x": 0.20, "rationale": "Full reach 3-link, light tubes for lower torque"},
{"n_links": 3, "lengths": [0.40, 0.35, 0.35], "widths": [0.08, 0.06, 0.05], "base_x": 0.18, "rationale": "Max length and stiffness, lowest sag among long arms"},
{"n_links": 4, "lengths": [0.32, 0.28, 0.25, 0.22], "widths": [0.06, 0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "4-link stiff, dexterous over obstacle"},
{"n_links": 4, "lengths": [0.30, 0.28, 0.24, 0.20], "widths": [0.04, 0.035, 0.03, 0.02], "base_x": 0.20, "rationale": "4-link light, full reach"},
{"n_links": 4, "lengths": [0.35, 0.30, 0.25, 0.20], "widths": [0.08, 0.06, 0.05, 0.04], "base_x": 0.15, "rationale": "4-link heavy and stiff, long reach margin"},
{"n_links": 5, "lengths": [0.25, 0.24, 0.22, 0.20, 0.18], "widths": [0.06, 0.05, 0.04, 0.035, 0.03], "base_x": 0.20, "rationale": "5-link max dexterity and folding"},
{"n_links": 5, "lengths": [0.24, 0.22, 0.20, 0.18, 0.16], "widths": [0.04, 0.035, 0.03, 0.025, 0.02], "base_x": 0.20, "rationale": "5-link light, about 1.0 m total"},
{"n_links": 3, "lengths": [0.36, 0.30, 0.28], "widths": [0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "Trimmed 0.94 m, farthest point marginal, less torque"},
{"n_links": 3, "lengths": [0.35, 0.28, 0.25], "widths": [0.04, 0.03, 0.025], "base_x": 0.20, "rationale": "0.88 m, gives up farthest targets for torque"},
{"n_links": 3, "lengths": [0.32, 0.26, 0.22], "widths": [0.04, 0.03, 0.02], "base_x": 0.20, "rationale": "0.80 m mid-front compromise"},
{"n_links": 3, "lengths": [0.30, 0.22, 0.18], "widths": [0.035, 0.03, 0.02], "base_x": 0.20, "rationale": "0.70 m low torque, near and mid targets"},
{"n_links": 2, "lengths": [0.40, 0.38], "widths": [0.05, 0.04], "base_x": 0.20, "rationale": "Longest 2-link, single distal motor"},
{"n_links": 2, "lengths": [0.38, 0.36], "widths": [0.03, 0.02], "base_x": 0.20, "rationale": "Long light 2-link"},
{"n_links": 2, "lengths": [0.30, 0.28], "widths": [0.03, 0.02], "base_x": 0.15, "rationale": "Medium 2-link, low torque"},
{"n_links": 2, "lengths": [0.22, 0.20], "widths": [0.02, 0.02], "base_x": 0.10, "rationale": "Short minimal-width 2-link, very low torque"},
{"n_links": 2, "lengths": [0.40, 0.40], "widths": [0.08, 0.06], "base_x": 0.20, "rationale": "Stiff long 2-link, low sag"},
{"n_links": 3, "lengths": [0.25, 0.20, 0.15], "widths": [0.03, 0.025, 0.02], "base_x": 0.10, "rationale": "Short 3-link folding onto near cluster"},
{"n_links": 4, "lengths": [0.28, 0.25, 0.22, 0.20], "widths": [0.05, 0.04, 0.03, 0.025], "base_x": 0.20, "rationale": "4-link 0.95 m medium taper"},
{"n_links": 4, "lengths": [0.26, 0.22, 0.18, 0.14], "widths": [0.04, 0.03, 0.025, 0.02], "base_x": 0.18, "rationale": "4-link 0.80 m light"},
{"n_links": 3, "lengths": [0.40, 0.30, 0.35], "widths": [0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "Long distal link drops behind obstacle"},
{"n_links": 3, "lengths": [0.40, 0.34, 0.30], "widths": [0.07, 0.05, 0.03], "base_x": 0.20, "rationale": "Strong taper, stiff root, light tip"},
{"n_links": 2, "lengths": [0.12, 0.10], "widths": [0.02, 0.02], "base_x": 0.10, "rationale": "Tiny arm, near cluster only, min torque and sag"},
{"n_links": 3, "lengths": [0.40, 0.40, 0.30], "widths": [0.06, 0.05, 0.04], "base_x": 0.12, "rationale": "1.1 m arm with large reach margin, base set back"}
]}
