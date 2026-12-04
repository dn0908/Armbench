Key Insights from Simulation DataObstacle-Wall Clearance Rule ($\text{base\_x} + L_1 < 0.45\text{ m}$): Designs 9–11 ($R = 0.91\text{ m}, \text{base\_x} = 0.15, L_1 = 0.32 \implies \text{base\_x} + L_1 = 0.47\text{ m}$) had worse reach_miss ($0.333$) than shorter Designs 12–14 ($R = 0.82\text{ m}, \text{base\_x} = 0.16, L_1 = 0.28 \implies \text{base\_x} + L_1 = 0.44\text{ m}$, reach_miss = 0.300) because $L_1$ collided with the obstacle's vertical front face at $x = 0.45\text{ m}$ when folding to reach close-in targets. Keeping $\text{base\_x} + L_1 \le 0.44\text{ m}$ eliminates this blockage.Joint-Compliance Sag Floor: Because each joint has finite torsional stiffness ($5000\text{ N}\cdot\text{m/rad}$), widening tubes beyond $\sim 0.060\text{ m}$ at the root (as in Design 5 vs. Design 4) adds tube weight that increases joint deflection more than it reduces beam bending. Optimal tapers peak around $0.055\text{–}0.065\text{ m}$ at the root and drop to minimum gauge ($0.020\text{–}0.024\text{ m}$) at the tip.Capturing the 29th Target ($\text{reach\_miss} = 0.033$): Pairing a shorter proximal link ($\text{base\_x} + L_1 \le 0.44\text{ m}$) with longer distal links—or using a 4-link arm—allows tight folding for close targets ((0.185, 0.112)) while still wrapping cleanly over $(0.45, 0.35)$ to reach the farthest top-right target (0.984, 0.562).Design RationalesDesign 1: Minimum-gauge 4-link full-workspace arm ($\text{base\_x} + L_1 = 0.39\text{ m}$, $R = 1.04\text{ m}$) using 3 mobile joints to wrap over the obstacle and reach all 29 valid targets (reach_miss = 0.033).Design 2: Mid-taper 4-link full-workspace arm ($44 \to 36 \to 28 \to 20\text{ mm}$) targeting reach_miss = 0.033 at the torque-stiffness knee ($\approx 17.3\text{ N}\cdot\text{m}$, $\approx 7.4\text{ mm}$ sag).Design 3: Optimal-stiffness tapered 4-link full-workspace arm ($65 \to 52 \to 38 \to 24\text{ mm}$) targeting reach_miss = 0.033 near the joint-compliance sag floor ($\approx 6.4\text{ mm}$).Design 4: Minimum-gauge asymmetric 3-link arm ($L = [0.32, 0.36, 0.37]$, $\text{base\_x} = 0.12$) keeping $\text{base\_x} + L_1 = 0.44\text{ m}$ while extending distal reach to capture all 29 reachable targets at 3-link torque ($\approx 15.5\text{ N}\cdot\text{m}$).Design 5: Mid-taper asymmetric 3-link arm ($42 \to 34 \to 22\text{ mm}$) targeting reach_miss = 0.033 with balanced torque ($\approx 16.3\text{ N}\cdot\text{m}$) and deflection ($\approx 6.4\text{ mm}$).Design 6: Optimal-stiffness asymmetric 3-link arm ($62 \to 48 \to 26\text{ mm}$) targeting reach_miss = 0.033 at minimum 3-link sag ($\approx 5.6\text{ mm}$, $\approx 17.3\text{ N}\cdot\text{m}$).Design 7: Minimum-gauge compact 28/30 3-link arm ($R = 0.98\text{ m}$, $\text{base\_x} = 0.13$) trimming $5\text{ cm}$ off prior Design 1 to cut torque to $\approx 14.2\text{ N}\cdot\text{m}$ and sag to $\approx 13.3\text{ mm}$.Design 8: Lightly tapered compact 28/30 3-link arm ($28 \to 24 \to 20\text{ mm}$) strictly dominating prior Design 2 ($\approx 14.4\text{ N}\cdot\text{m}$ torque, $\approx 8.1\text{ mm}$ sag).Design 9: Mid-taper compact 28/30 3-link arm ($42 \to 34 \to 22\text{ mm}$) strictly dominating prior Design 3 ($\approx 14.9\text{ N}\cdot\text{m}$ torque, $\approx 5.5\text{ mm}$ sag).Design 10: Optimal-stiffness compact 28/30 3-link arm ($60 \to 46 \to 24\text{ mm}$) strictly dominating prior Design 4 ($\approx 15.7\text{ N}\cdot\text{m}$ torque, $\approx 4.8\text{ mm}$ sag).Design 11: Minimum-gauge obstacle-safe bridge 3-link arm ($L = [0.29, 0.31, 0.31]$, $\text{base\_x} = 0.14$) filling the reach_miss gap ($\approx 0.133\text{–}0.167$) at $\approx 13.1\text{ N}\cdot\text{m}$ torque.Design 12: Mid-taper obstacle-safe bridge 3-link arm ($42 \to 33 \to 22\text{ mm}$) cutting sag to $\approx 4.6\text{ mm}$ at $\approx 13.7\text{ N}\cdot\text{m}$ torque.Design 13: Optimal-stiffness obstacle-safe bridge 3-link arm ($60 \to 45 \to 24\text{ mm}$) pushing sag down to $\approx 4.0\text{ mm}$ at $\approx 14.4\text{ N}\cdot\text{m}$ torque.Design 14: Minimum-gauge forward-shifted short 3-link arm ($R = 0.77\text{ m}$, $\text{base\_x} = 0.18$) capturing low behind-obstacle targets at $\approx 11.0\text{ N}\cdot\text{m}$ torque ($\approx 6.9\text{ mm}$ sag).Design 15: Mid-taper forward-shifted short 3-link arm ($42 \to 33 \to 22\text{ mm}$) achieving $\approx 3.1\text{ mm}$ sag at $\approx 11.5\text{ N}\cdot\text{m}$ torque.Design 16: Optimal-stiffness forward-shifted short 3-link arm ($58 \to 44 \to 22\text{ mm}$) reducing sag to $\approx 2.75\text{ mm}$ at $\approx 12.1\text{ N}\cdot\text{m}$ torque.Design 17: Trimmed-tip max-reach 2-link arm ($L = [0.40, 0.40]$, $62 \to 42\text{ mm}$) matching prior Design 17's $\approx 2.4\text{ mm}$ sag while cutting torque from $12.45$ to $\approx 11.5\text{ N}\cdot\text{m}$.Design 18: Minimum-gauge $R = 0.70\text{ m}$ 2-link arm ($\text{base\_x} = 0.20$) bridging the 2-link reach_miss gap ($\approx 0.500\text{–}0.567$) at $\approx 8.7\text{ N}\cdot\text{m}$ torque and $\approx 4.5\text{ mm}$ sag.Design 19: Stiff-taper $R = 0.70\text{ m}$ 2-link arm ($58 \to 38\text{ mm}$) cutting sag to $\approx 1.8\text{ mm}$ at $\approx 9.6\text{ N}\cdot\text{m}$ torque.Design 20: Minimum-gauge $R = 0.60\text{ m}$ 2-link arm ($\text{base\_x} = 0.20$) covering upper/mid targets (reach_miss $\approx 0.600\text{–}0.667$) at $\approx 7.4\text{ N}\cdot\text{m}$ torque and $\approx 2.9\text{ mm}$ sag.Design 21: Stiff-taper $R = 0.60\text{ m}$ 2-link arm ($55 \to 35\text{ mm}$) achieving $\approx 1.25\text{ mm}$ sag at $\approx 8.1\text{ N}\cdot\text{m}$ torque.Design 22: Trimmed-width medium 2-link arm ($L = [0.24, 0.22]$, $50 \to 32\text{ mm}$) matching prior Design 21's $\approx 0.68\text{ mm}$ sag at lower torque ($\approx 5.95\text{ N}\cdot\text{m}$).Design 23: Minimum-gauge $R = 0.38\text{ m}$ 2-link arm ($\text{base\_x} = 0.17$) bridging the reach_miss = 0.767 to 0.833 gap at $\approx 4.6\text{ N}\cdot\text{m}$ torque and $\approx 0.90\text{ mm}$ sag.Design 24: Minimum-gauge $R = 0.22\text{ m}$ 2-link arm ($\text{base\_x} = 0.11$) tuned so all 4 close targets lie outside its $\pm 150^\circ$ dead zone at $\approx 2.60\text{ N}\cdot\text{m}$ torque ($\approx 0.22\text{ mm}$ sag).Design 25: Trimmed-width global minimum-sag 2-link arm ($L = [0.08, 0.08]$, $55 \to 35\text{ mm}$) holding the $0.08\text{ mm}$ joint-compliance sag floor while cutting torque to $\approx 1.92\text{ N}\cdot\text{m}$.JSON{
  "designs": [
    {
      "n_links": 4,
      "lengths": [0.27, 0.26, 0.26, 0.25],
      "widths": [0.02, 0.02, 0.02, 0.02],
      "base_x": 0.12,
      "rationale": "Minimum-gauge 4-link full-workspace arm (base_x + L1 = 0.39 m, R = 1.04 m) reaching all 29 valid targets at minimum 4-link torque."
    },
    {
      "n_links": 4,
      "lengths": [0.27, 0.26, 0.26, 0.25],
      "widths": [0.044, 0.036, 0.028, 0.02],
      "base_x": 0.12,
      "rationale": "Mid-taper 4-link full-workspace arm targeting reach_miss = 0.033 at the torque-stiffness knee (~17.3 Nm, ~7.4 mm sag)."
    },
    {
      "n_links": 4,
      "lengths": [0.27, 0.26, 0.26, 0.25],
      "widths": [0.065, 0.052, 0.038, 0.024],
      "base_x": 0.12,
      "rationale": "Optimal-stiffness tapered 4-link full-workspace arm targeting reach_miss = 0.033 near the joint-compliance sag floor (~6.4 mm)."
    },
    {
      "n_links": 3,
      "lengths": [0.32, 0.36, 0.37],
      "widths": [0.02, 0.02, 0.02],
      "base_x": 0.12,
      "rationale": "Minimum-gauge asymmetric 3-link arm (base_x + L1 = 0.44 m, R = 1.05 m) extending distal reach to capture all 29 valid targets at ~15.5 Nm."
    },
    {
      "n_links": 3,
      "lengths": [0.32, 0.36, 0.37],
      "widths": [0.042, 0.034, 0.022],
      "base_x": 0.12,
      "rationale": "Mid-taper asymmetric 3-link arm targeting reach_miss = 0.033 with balanced torque (~16.3 Nm) and tip deflection (~6.4 mm)."
    },
    {
      "n_links": 3,
      "lengths": [0.32, 0.36, 0.37],
      "widths": [0.062, 0.048, 0.026],
      "base_x": 0.12,
      "rationale": "Optimal-stiffness asymmetric 3-link arm targeting reach_miss = 0.033 at minimum 3-link sag (~5.6 mm, ~17.3 Nm)."
    },
    {
      "n_links": 3,
      "lengths": [0.31, 0.33, 0.34],
      "widths": [0.02, 0.02, 0.02],
      "base_x": 0.13,
      "rationale": "Minimum-gauge compact 28/30 3-link arm (R = 0.98 m, base_x = 0.13) cutting torque to ~14.2 Nm and sag to ~13.3 mm."
    },
    {
      "n_links": 3,
      "lengths": [0.31, 0.33, 0.34],
      "widths": [0.028, 0.024, 0.02],
      "base_x": 0.13,
      "rationale": "Lightly tapered compact 28/30 3-link arm strictly dominating prior Design 2 (~14.4 Nm torque, ~8.1 mm sag)."
    },
    {
      "n_links": 3,
      "lengths": [0.31, 0.33, 0.34],
      "widths": [0.042, 0.034, 0.022],
      "base_x": 0.13,
      "rationale": "Mid-taper compact 28/30 3-link arm strictly dominating prior Design 3 (~14.9 Nm torque, ~5.5 mm sag)."
    },
    {
      "n_links": 3,
      "lengths": [0.31, 0.33, 0.34],
      "widths": [0.06, 0.046, 0.024],
      "base_x": 0.13,
      "rationale": "Optimal-stiffness compact 28/30 3-link arm strictly dominating prior Design 4 (~15.7 Nm torque, ~4.8 mm sag)."
    },
    {
      "n_links": 3,
      "lengths": [0.29, 0.31, 0.31],
      "widths": [0.02, 0.02, 0.02],
      "base_x": 0.14,
      "rationale": "Minimum-gauge obstacle-safe bridge 3-link arm (base_x + L1 = 0.43 m, R = 0.91 m) filling the reach_miss ~ 0.15 gap at ~13.1 Nm."
    },
    {
      "n_links": 3,
      "lengths": [0.29, 0.31, 0.31],
      "widths": [0.042, 0.033, 0.022],
      "base_x": 0.14,
      "rationale": "Mid-taper obstacle-safe bridge 3-link arm cutting sag to ~4.6 mm at ~13.7 Nm torque across ~25-26/30 targets."
    },
    {
      "n_links": 3,
      "lengths": [0.29, 0.31, 0.31],
      "widths": [0.06, 0.045, 0.024],
      "base_x": 0.14,
      "rationale": "Optimal-stiffness obstacle-safe bridge 3-link arm pushing sag down to ~4.0 mm at ~14.4 Nm torque."
    },
    {
      "n_links": 3,
      "lengths": [0.25, 0.26, 0.26],
      "widths": [0.02, 0.02, 0.02],
      "base_x": 0.18,
      "rationale": "Minimum-gauge forward-shifted short 3-link arm (R = 0.77 m, base_x = 0.18) capturing low rear targets at ~11.0 Nm (~6.9 mm sag)."
    },
    {
      "n_links": 3,
      "lengths": [0.25, 0.26, 0.26],
      "widths": [0.042, 0.033, 0.022],
      "base_x": 0.18,
      "rationale": "Mid-taper forward-shifted short 3-link arm achieving ~3.1 mm sag at ~11.5 Nm torque."
    },
    {
      "n_links": 3,
      "lengths": [0.25, 0.26, 0.26],
      "widths": [0.058, 0.044, 0.022],
      "base_x": 0.18,
      "rationale": "Optimal-stiffness forward-shifted short 3-link arm reducing sag to ~2.75 mm at ~12.1 Nm torque."
    },
    {
      "n_links": 2,
      "lengths": [0.4, 0.4],
      "widths": [0.062, 0.042],
      "base_x": 0.2,
      "rationale": "Trimmed-tip max-reach 2-link arm matching prior Design 17's ~2.4 mm sag while cutting torque from 12.45 to ~11.5 Nm."
    },
    {
      "n_links": 2,
      "lengths": [0.35, 0.35],
      "widths": [0.02, 0.02],
      "base_x": 0.2,
      "rationale": "Minimum-gauge R = 0.70 m 2-link arm bridging the 2-link reach_miss gap (~0.50-0.57) at ~8.7 Nm torque and ~4.5 mm sag."
    },
    {
      "n_links": 2,
      "lengths": [0.35, 0.35],
      "widths": [0.058, 0.038],
      "base_x": 0.2,
      "rationale": "Stiff-taper R = 0.70 m 2-link arm cutting tip deflection to ~1.8 mm at ~9.6 Nm torque."
    },
    {
      "n_links": 2,
      "lengths": [0.3, 0.3],
      "widths": [0.02, 0.02],
      "base_x": 0.2,
      "rationale": "Minimum-gauge R = 0.60 m 2-link arm covering upper/mid targets (reach_miss ~ 0.60-0.67) at ~7.4 Nm torque and ~2.9 mm sag."
    },
    {
      "n_links": 2,
      "lengths": [0.3, 0.3],
      "widths": [0.055, 0.035],
      "base_x": 0.2,
      "rationale": "Stiff-taper R = 0.60 m 2-link arm achieving ~1.25 mm sag at ~8.1 Nm torque."
    },
    {
      "n_links": 2,
      "lengths": [0.24, 0.22],
      "widths": [0.05, 0.032],
      "base_x": 0.18,
      "rationale": "Trimmed-width medium 2-link arm matching prior Design 21's ~0.68 mm sag at lower shoulder torque (~5.95 Nm)."
    },
    {
      "n_links": 2,
      "lengths": [0.2, 0.18],
      "widths": [0.02, 0.02],
      "base_x": 0.17,
      "rationale": "Minimum-gauge R = 0.38 m 2-link arm bridging the reach_miss = 0.767 to 0.833 gap at ~4.6 Nm torque and ~0.90 mm sag."
    },
    {
      "n_links": 2,
      "lengths": [0.11, 0.11],
      "widths": [0.02, 0.02],
      "base_x": 0.11,
      "rationale": "Minimum-gauge R = 0.22 m 2-link arm positioned so all 4 close targets clear its dead zone at ~2.60 Nm (~0.22 mm sag)."
    },
    {
      "n_links": 2,
      "lengths": [0.08, 0.08],
      "widths": [0.055, 0.035],
      "base_x": 0.13,
      "rationale": "Trimmed-width global minimum-sag 2-link arm holding the 0.08 mm sag floor while cutting torque to ~1.92 Nm."
    }
  ]
}
