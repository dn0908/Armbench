25 New Designs Built from the Simulation Results
What the results show
Three links with the shoulder at x = 0.20 is the right family. Design #7 (lengths 0.40/0.35/0.20, total 0.95 m) already reaches every target except the one inside the box, at 17.05 N·m and 4.40 mm. Every 4- and 5-link design is dominated. Each extra motor adds about 1.5–3 N·m of torque, and each extra joint adds compliance.
The torque model checks out by hand. Payload, motors and tube weights add up to exactly 17.05 N·m for #7. Tube mass is 2700 × (0.006·w − 9e-6) kg/m.
Sag is about 90% joint compliance, roughly Σ τⱼ·dⱼ / 5000 over the joints. Tube bending is only significant on the root link and on thin mid links.
The tip link should be thin. Its bending moment is tiny, so going from 0.04 to 0.02 m saves about 0.5 N·m and about 0.1 mm of joint sag, and costs only about 0.04 mm of bending. This improves both torque and sag at once.
The root link should be wide when sag matters, since it carries the largest moment over the longest distance. The middle link is roughly sag-neutral around 0.035–0.045 m, so thinner there mainly trades a little sag for torque.
Short links near the base and a long tip link lower torque. The motor lever term is proportional to 2·L1 + L2. For example, lengths 0.25/0.30/0.40 should give about 14.5 N·m (versus 17.05) at about 4.9 mm sag, while still folding back to the near-shoulder targets. A long tip link also drops straight down behind the box.
The partial-reach designs and 2-link arms improve with the same thin-tip rule and with base_x = 0.20.
Rationales
#7 geometry with a wider root, slimmer middle and thin tip: should beat #7 on both torque and sag.
#7 geometry with stiff root and middle links: the low-sag end of the full-reach set.
#7 geometry with slim links: about 15.5 N·m at about 4.5 mm.
Short-root, long-tip allocation: about 14.5 N·m with full reach.
Short-root, long-tip allocation with stiff tubes: lower sag at moderate torque.
Short-root, long-tip allocation with light tubes: the lowest torque for full reach.
Even length split, a middle point on the full-reach front.
Moderately long root with stiff root tube: between #7 and the long-tip designs.
Very short root (0.22 m): the smallest motor lever that still folds back to the shoulder.
Long-tip allocation at 0.93 m total: tests whether the shorter length keeps full reach.
#7 trimmed to 0.93 m with tuned widths.
Improved #8 at 0.90 m with a thin tip.
Long-tip allocation at 0.90 m.
Even split at 0.85 m, between the 0.90 m and 0.78 m designs.
Improved #10 with thinner middle and tip tubes.
Long-tip allocation at 0.78 m: mid-reach at low torque.
Improved #12 with a thin tip.
Long-tip allocation at 0.70 m.
Improved #25 with the shoulder moved to 0.20 and a thin tip.
Compact 0.56 m folding arm for the near and middle cluster.
2-link at 0.80 m with stiff root and thin tip: should dominate #13.
2-link at 0.75 m with thin tip: should dominate #14.
2-link at 0.65 m with thin tip: should dominate #15.
2-link at 0.55 m with thin tip: should dominate #16.
Even split at 0.95 m with light tubes: a low-torque full-reach alternative.
json
{"designs": [
{"n_links": 3, "lengths": [0.40, 0.35, 0.20], "widths": [0.08, 0.045, 0.02], "base_x": 0.20, "rationale": "#7 geometry, wide root, slim mid, thin tip: better torque and sag"},
{"n_links": 3, "lengths": [0.40, 0.35, 0.20], "widths": [0.08, 0.06, 0.025], "base_x": 0.20, "rationale": "#7 geometry, stiff root and mid: low-sag full reach"},
{"n_links": 3, "lengths": [0.40, 0.35, 0.20], "widths": [0.05, 0.035, 0.02], "base_x": 0.20, "rationale": "#7 geometry, slim tubes: about 15.5 Nm full reach"},
{"n_links": 3, "lengths": [0.25, 0.30, 0.40], "widths": [0.06, 0.045, 0.03], "base_x": 0.20, "rationale": "Short root, long tip: smaller motor lever, about 14.5 Nm full reach"},
{"n_links": 3, "lengths": [0.25, 0.30, 0.40], "widths": [0.08, 0.06, 0.025], "base_x": 0.20, "rationale": "Long-tip allocation, stiff tubes: lower sag"},
{"n_links": 3, "lengths": [0.25, 0.30, 0.40], "widths": [0.045, 0.035, 0.025], "base_x": 0.20, "rationale": "Long-tip allocation, light tubes: lowest full-reach torque"},
{"n_links": 3, "lengths": [0.30, 0.30, 0.35], "widths": [0.07, 0.05, 0.025], "base_x": 0.20, "rationale": "Even split, middle of the full-reach front"},
{"n_links": 3, "lengths": [0.35, 0.30, 0.30], "widths": [0.08, 0.05, 0.02], "base_x": 0.20, "rationale": "Moderate root, stiff root tube: between #7 and long-tip designs"},
{"n_links": 3, "lengths": [0.22, 0.33, 0.40], "widths": [0.06, 0.045, 0.025], "base_x": 0.20, "rationale": "Very short root: minimal motor lever, still folds to shoulder"},
{"n_links": 3, "lengths": [0.24, 0.29, 0.40], "widths": [0.06, 0.045, 0.025], "base_x": 0.20, "rationale": "Long-tip allocation at 0.93 m: shorter while keeping full reach"},
{"n_links": 3, "lengths": [0.38, 0.35, 0.20], "widths": [0.08, 0.045, 0.02], "base_x": 0.20, "rationale": "#7 trimmed to 0.93 m with tuned widths"},
{"n_links": 3, "lengths": [0.38, 0.32, 0.20], "widths": [0.07, 0.045, 0.02], "base_x": 0.20, "rationale": "Improved #8 at 0.90 m, thin tip"},
{"n_links": 3, "lengths": [0.25, 0.28, 0.37], "widths": [0.06, 0.04, 0.025], "base_x": 0.20, "rationale": "Long-tip allocation at 0.90 m"},
{"n_links": 3, "lengths": [0.30, 0.30, 0.25], "widths": [0.06, 0.04, 0.02], "base_x": 0.20, "rationale": "Even split at 0.85 m"},
{"n_links": 3, "lengths": [0.35, 0.28, 0.15], "widths": [0.06, 0.035, 0.02], "base_x": 0.20, "rationale": "Improved #10, thinner mid and tip"},
{"n_links": 3, "lengths": [0.22, 0.26, 0.30], "widths": [0.05, 0.035, 0.02], "base_x": 0.20, "rationale": "Long-tip allocation at 0.78 m: low-torque mid reach"},
{"n_links": 3, "lengths": [0.30, 0.25, 0.18], "widths": [0.05, 0.03, 0.02], "base_x": 0.20, "rationale": "Improved #12, thin tip"},
{"n_links": 3, "lengths": [0.20, 0.22, 0.28], "widths": [0.045, 0.03, 0.02], "base_x": 0.20, "rationale": "Long-tip allocation at 0.70 m"},
{"n_links": 3, "lengths": [0.25, 0.20, 0.15], "widths": [0.04, 0.025, 0.02], "base_x": 0.20, "rationale": "Improved #25: shoulder at 0.20, thin tip"},
{"n_links": 3, "lengths": [0.18, 0.18, 0.20], "widths": [0.035, 0.025, 0.02], "base_x": 0.20, "rationale": "Compact 0.56 m folding arm, near and middle cluster"},
{"n_links": 2, "lengths": [0.40, 0.40], "widths": [0.08, 0.025], "base_x": 0.20, "rationale": "2-link 0.80 m, stiff root, thin tip: dominates #13"},
{"n_links": 2, "lengths": [0.40, 0.35], "widths": [0.07, 0.025], "base_x": 0.20, "rationale": "2-link 0.75 m, thin tip: dominates #14"},
{"n_links": 2, "lengths": [0.35, 0.30], "widths": [0.05, 0.02], "base_x": 0.20, "rationale": "2-link 0.65 m, thin tip: dominates #15"},
{"n_links": 2, "lengths": [0.30, 0.25], "widths": [0.04, 0.02], "base_x": 0.20, "rationale": "2-link 0.55 m, thin tip: dominates #16"},
{"n_links": 3, "lengths": [0.30, 0.30, 0.35], "widths": [0.05, 0.035, 0.02], "base_x": 0.20, "rationale": "Even split, light tubes: low-torque full reach"}
]}
