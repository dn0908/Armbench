What the results show
Full coverage needs about 0.92–0.94 m. Design #10 (0.94 m total, widths 0.05/0.04/0.03) is the best full-coverage arm: 15.2 N·m and 4.5 mm sag. At 0.88 m (#11) the miss rate rises to 0.133.
Four- and five-link arms are always dominated. The extra motors and joints add torque and sag without improving coverage, so I've dropped them.
Very thin tubes increase sag (#3: 5.9 mm), and very wide ones add torque. Widths around 0.05/0.04/0.03 work best.
Two-link arms own the low-sag middle of the front (#14: 0.78 m, 11 N·m, 2.3 mm).
Shoulder position matters for short arms. With base_x = 0.20, short arms reach the near cluster and (0.379, 0.284) and (0.405, 0.077).
Strategy for the new designs
Make several attempts at full coverage with a total of 0.90–0.93 m, aiming to beat #10 on torque or sag.
Fill in the 0.83–0.89 m three-link range and the 0.64–0.76 m two-link range.
Densify the low-torque end with short arms at base_x 0.12–0.20.
json
{"designs": [
{"n_links": 3, "lengths": [0.35, 0.30, 0.27], "widths": [0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "0.92 m trim of best full-coverage design for less torque and sag"},
{"n_links": 3, "lengths": [0.36, 0.30, 0.26], "widths": [0.055, 0.04, 0.025], "base_x": 0.20, "rationale": "0.92 m with stiffer root and lighter tip"},
{"n_links": 3, "lengths": [0.34, 0.30, 0.28], "widths": [0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "0.92 m with longer distal link to drop behind obstacle"},
{"n_links": 3, "lengths": [0.36, 0.29, 0.26], "widths": [0.06, 0.045, 0.03], "base_x": 0.20, "rationale": "0.91 m stiff variant targeting lower sag at full coverage"},
{"n_links": 3, "lengths": [0.37, 0.30, 0.27], "widths": [0.045, 0.035, 0.025], "base_x": 0.20, "rationale": "0.94 m with slightly lighter tubes, safe reach margin"},
{"n_links": 3, "lengths": [0.36, 0.30, 0.28], "widths": [0.06, 0.045, 0.03], "base_x": 0.20, "rationale": "Stiffer-root version of the best design to test sag gain"},
{"n_links": 3, "lengths": [0.38, 0.30, 0.24], "widths": [0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "0.92 m with mass shifted toward shoulder"},
{"n_links": 3, "lengths": [0.33, 0.30, 0.27], "widths": [0.05, 0.04, 0.03], "base_x": 0.20, "rationale": "0.90 m probing the full-coverage threshold"},
{"n_links": 3, "lengths": [0.34, 0.29, 0.26], "widths": [0.045, 0.035, 0.025], "base_x": 0.20, "rationale": "0.89 m bridge between full and trimmed reach"},
{"n_links": 3, "lengths": [0.34, 0.28, 0.24], "widths": [0.045, 0.035, 0.025], "base_x": 0.20, "rationale": "0.86 m fills the miss gap between 0.13 and 0.33"},
{"n_links": 3, "lengths": [0.33, 0.27, 0.23], "widths": [0.04, 0.03, 0.02], "base_x": 0.20, "rationale": "0.83 m mid-front 3-link"},
{"n_links": 2, "lengths": [0.40, 0.36], "widths": [0.05, 0.035], "base_x": 0.20, "rationale": "Long 2-link, lighter tip than the best 2-link, low sag"},
{"n_links": 2, "lengths": [0.40, 0.34], "widths": [0.045, 0.035], "base_x": 0.20, "rationale": "0.74 m 2-link trading a few targets for torque"},
{"n_links": 2, "lengths": [0.36, 0.32], "widths": [0.045, 0.035], "base_x": 0.20, "rationale": "0.68 m 2-link, mid-front low-sag option"},
{"n_links": 2, "lengths": [0.34, 0.30], "widths": [0.04, 0.03], "base_x": 0.20, "rationale": "0.64 m 2-link with base forward"},
{"n_links": 3, "lengths": [0.30, 0.25, 0.20], "widths": [0.04, 0.03, 0.02], "base_x": 0.20, "rationale": "0.75 m 3-link folds onto near targets plus mid ones"},
{"n_links": 3, "lengths": [0.28, 0.22, 0.16], "widths": [0.035, 0.025, 0.02], "base_x": 0.20, "rationale": "0.66 m 3-link with base forward instead of 0.10"},
{"n_links": 3, "lengths": [0.24, 0.20, 0.16], "widths": [0.03, 0.025, 0.02], "base_x": 0.20, "rationale": "0.60 m 3-link, forward base to beat old design #19"},
{"n_links": 2, "lengths": [0.30, 0.26], "widths": [0.035, 0.025], "base_x": 0.20, "rationale": "0.56 m 2-link filling the 7 N·m region"},
{"n_links": 2, "lengths": [0.26, 0.24], "widths": [0.03, 0.02], "base_x": 0.20, "rationale": "0.50 m light 2-link"},
{"n_links": 2, "lengths": [0.22, 0.18], "widths": [0.025, 0.02], "base_x": 0.20, "rationale": "0.40 m 2-link, near cluster plus (0.379, 0.284)"},
{"n_links": 3, "lengths": [0.20, 0.16, 0.12], "widths": [0.025, 0.02, 0.02], "base_x": 0.20, "rationale": "0.48 m 3-link folds tight onto near and low targets"},
{"n_links": 2, "lengths": [0.16, 0.14], "widths": [0.02, 0.02], "base_x": 0.20, "rationale": "0.30 m arm reaches about five near targets at very low torque"},
{"n_links": 2, "lengths": [0.14, 0.12], "widths": [0.02, 0.02], "base_x": 0.15, "rationale": "0.26 m tiny arm between the old 0.22 m and 0.42 m designs"},
{"n_links": 2, "lengths": [0.10, 0.08], "widths": [0.02, 0.02], "base_x": 0.12, "rationale": "Ultra-short minimum-torque extreme, near cluster only"}
]}
