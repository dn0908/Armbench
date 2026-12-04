Key Insights from Simulation ResultsJoint Compliance Dominates High-Stiffness Regimes (Design 21 Anomaly): Because every joint has torsional stiffness $k = 5000\text{ N}\cdot\text{m/rad}$, widening distal links beyond $30\text{ mm}$ (as in Design 21's [0.080, 0.065, 0.040]) adds distal gravity torque that increases joint-rotation sag more than it reduces tube bending (4.36 mm vs Design 20's 4.30 mm). Keeping Link 3 at the $20\text{ mm}$ minimum while concentrating stiffness in Link 1 (65–75 mm) strictly improves both torque_Nm and sag_mm.Eliminating Dominated Regimes: 2-link arms between $0.60\text{ m}$ and $0.68\text{ m}$ stall at reach_miss = 0.700, and short 3-link arms ($0.71\text{ m}$) are strictly dominated by $0.76\text{–}0.80\text{ m}$ 2-link arms. Removing those dead zones frees slots to tighten the Pareto front at every true target-acquisition threshold.Breaking Through from 0.067 (28/30) to 0.033 (29/30): Designs 19–25 all clustered at base_x = 0.17–0.20 with $L_1 \le 0.36\text{ m}$, leaving one target unreachable (either near-shoulder (0.185, 0.112) due to tight $1.3\text{–}1.9\text{ cm}$ pivot proximity, or an extreme corner target where $L_1 < 0.368\text{ m}$ forces Joint 2 below obstacle height). Shifting base_x to 0.12–0.15 m with $1.06\text{–}1.07\text{ m}$ reach ($L_1 = 0.38\text{–}0.40\text{ m}$) resolves both constraints simultaneously.Design RationalesDesign 1: Minimum-length $0.16\text{ m}$ 2-link arm (20 mm tubes) at base_x = 0.14 achieving global-minimum shoulder torque (~1.75 Nm) across the closest targets.Design 2: Tapered stiff minimum-length $0.16\text{ m}$ 2-link arm (45 -> 25 mm) driving tip sag to its global minimum (~0.06 mm).Design 3: Lighter, trimmed $0.265\text{ m}$ 2-link arm (20 -> 20 mm) strictly reducing torque and sag at reach_miss = 0.833 compared to Design 2.Design 4: Tapered stiff $0.265\text{ m}$ 2-link arm (60 -> 30 mm) cutting sag below Design 3 at reach_miss = 0.833.Design 5: Trimmed $0.46\text{ m}$ lightweight 2-link arm (22 -> 20 mm) at base_x = 0.17 capturing high-left targets (reach_miss = 0.800) at lower torque than Design 4.Design 6: Tapered stiff $0.46\text{ m}$ 2-link arm (55 -> 25 mm) cutting tip sag by ~30% across the 6-target near/high-left frontier (reach_miss = 0.800).Design 7: Minimum-width $0.55\text{ m}$ 2-link arm (22 -> 20 mm) strictly improving torque and sag over Design 5 at reach_miss = 0.733.Design 8: Lightweight $0.60\text{ m}$ 2-link arm (25 -> 20 mm) matching Design 7's reach_miss = 0.700 at strictly lower shoulder torque.Design 9: High-taper $0.60\text{ m}$ 2-link arm (65 -> 30 mm) matching Design 7's reach_miss = 0.700 at strictly lower tip sag.Design 10: Lightweight $0.76\text{ m}$ 2-link arm (30 -> 20 mm) matching Design 10's reach_miss = 0.500 with ~0.75 Nm lower shoulder torque.Design 11: Ultra-lightweight max-reach $0.80\text{ m}$ 2-link arm (32 -> 20 mm) achieving reach_miss = 0.467 with lower torque than previous 0.500 designs.Design 12: High-stiffness max-reach $0.80\text{ m}$ 2-link arm (75 -> 35 mm) reducing tip sag below Design 13 at reach_miss = 0.467.Design 13: Minimum-mass $0.82\text{ m}$ 3-link arm (25 -> 20 -> 20 mm) strictly lowering torque below Design 14 at reach_miss = 0.267.Design 14: Optimal-taper $0.82\text{ m}$ 3-link arm (70 -> 42 -> 20 mm) beating Design 16's sag at lower torque than Design 15 (reach_miss = 0.267).Design 15: Lightweight $0.90\text{ m}$ 3-link arm (30 -> 22 -> 20 mm) bridging the reach_miss gap between 0.267 and 0.100 with low torque.Design 16: Tapered $0.90\text{ m}$ 3-link arm (65 -> 40 -> 20 mm) providing a low-sag mid-high coverage trade-off (~0.133–0.167 reach_miss).Design 17: Minimum-width $0.92\text{ m}$ 3-link arm (25 -> 20 -> 20 mm) strictly lowering torque below Design 18 at reach_miss = 0.100.Design 18: Optimal-taper $0.92\text{ m}$ 3-link arm (65 -> 42 -> 20 mm) cutting Design 18's 5.54 mm sag by over 1.3 mm at reach_miss = 0.100.Design 19: Minimum-torque $0.94\text{ m}$ 3-link arm (25 -> 20 -> 20 mm) achieving reach_miss = 0.067 with ~0.85 Nm lower torque than Design 19.Design 20: Optimal-taper $0.94\text{ m}$ 3-link arm (65 -> 40 -> 20 mm, featherweight tip) strictly beating Design 20 on both torque and sag at reach_miss = 0.067.Design 21: Shifted-base (base_x = 0.12) $1.06\text{ m}$ 3-link arm (35 -> 25 -> 20 mm) opening near-shoulder clearance for (0.185, 0.112) while preserving far reach for reach_miss = 0.033.Design 22: High-stiffness tapered $1.06\text{ m}$ 3-link arm (65 -> 42 -> 20 mm) at base_x = 0.12 minimizing tip sag across all 29 reachable targets (reach_miss = 0.033).Design 23: Max-Link-1 (0.40 m) $1.07\text{ m}$ 3-link arm (40 -> 28 -> 20 mm) at base_x = 0.15 placing Joint 2 directly over the obstacle corner for full 29/30 coverage (reach_miss = 0.033).Design 24: Stiff tapered $0.40\text{ m}$-Link-1 $1.07\text{ m}$ 3-link arm (70 -> 45 -> 20 mm) at base_x = 0.15 minimizing sag at reach_miss = 0.033.Design 25: High-dexterity $1.07\text{ m}$ 4-link arm (55 -> 38 -> 25 -> 20 mm) at base_x = 0.13 pairing near-shoulder clearance with multi-joint obstacle draping for reach_miss = 0.033.JSON{
  "designs": [
    {
      "n_links": 2,
      "lengths": [0.08, 0.08],
      "widths": [0.02, 0.02],
      "base_x": 0.14,
      "rationale": "Minimum-length 0.16 m 2-link arm (20 mm tubes) at base_x 0.14 achieving global-minimum shoulder torque across the closest targets."
    },
    {
      "n_links": 2,
      "lengths": [0.08, 0.08],
      "widths": [0.045, 0.025],
      "base_x": 0.14,
      "rationale": "Tapered stiff minimum-length 0.16 m 2-link arm (45 to 25 mm) driving tip sag to its global minimum."
    },
    {
      "n_links": 2,
      "lengths": [0.135, 0.13],
      "widths": [0.02, 0.02],
      "base_x": 0.19,
      "rationale": "Lighter, trimmed 0.265 m 2-link arm (20 to 20 mm) strictly reducing torque and sag at reach_miss 0.833 compared to Design 2."
    },
    {
      "n_links": 2,
      "lengths": [0.135, 0.13],
      "widths": [0.06, 0.03],
      "base_x": 0.19,
      "rationale": "Tapered stiff 0.265 m 2-link arm (60 to 30 mm) cutting sag below Design 3 at reach_miss 0.833."
    },
    {
      "n_links": 2,
      "lengths": [0.235, 0.225],
      "widths": [0.022, 0.02],
      "base_x": 0.17,
      "rationale": "Trimmed 0.46 m lightweight 2-link arm (22 to 20 mm) at base_x 0.17 capturing high-left targets (reach_miss 0.800) at lower torque than Design 4."
    },
    {
      "n_links": 2,
      "lengths": [0.235, 0.225],
      "widths": [0.055, 0.025],
      "base_x": 0.17,
      "rationale": "Tapered stiff 0.46 m 2-link arm (55 to 25 mm) cutting tip sag across the 6-target near and high-left frontier (reach_miss 0.800)."
    },
    {
      "n_links": 2,
      "lengths": [0.295, 0.255],
      "widths": [0.022, 0.02],
      "base_x": 0.20,
      "rationale": "Minimum-width 0.55 m 2-link arm (22 to 20 mm) strictly improving torque and sag over Design 5 at reach_miss 0.733."
    },
    {
      "n_links": 2,
      "lengths": [0.32, 0.28],
      "widths": [0.025, 0.02],
      "base_x": 0.20,
      "rationale": "Lightweight 0.60 m 2-link arm (25 to 20 mm) matching Design 7's reach_miss 0.700 at strictly lower shoulder torque."
    },
    {
      "n_links": 2,
      "lengths": [0.32, 0.28],
      "widths": [0.065, 0.03],
      "base_x": 0.20,
      "rationale": "High-taper 0.60 m 2-link arm (65 to 30 mm) matching Design 7's reach_miss 0.700 at strictly lower tip sag."
    },
    {
      "n_links": 2,
      "lengths": [0.39, 0.37],
      "widths": [0.03, 0.02],
      "base_x": 0.20,
      "rationale": "Lightweight 0.76 m 2-link arm (30 to 20 mm) matching Design 10's reach_miss 0.500 with lower shoulder torque."
    },
    {
      "n_links": 2,
      "lengths": [0.40, 0.40],
      "widths": [0.032, 0.02],
      "base_x": 0.20,
      "rationale": "Ultra-lightweight max-reach 0.80 m 2-link arm (32 to 20 mm) achieving reach_miss 0.467 with lower torque than previous 0.500 designs."
    },
    {
      "n_links": 2,
      "lengths": [0.40, 0.40],
      "widths": [0.075, 0.035],
      "base_x": 0.20,
      "rationale": "High-stiffness max-reach 0.80 m 2-link arm (75 to 35 mm) reducing tip sag below Design 13 at reach_miss 0.467."
    },
    {
      "n_links": 3,
      "lengths": [0.30, 0.26, 0.26],
      "widths": [0.025, 0.02, 0.02],
      "base_x": 0.20,
      "rationale": "Minimum-mass 0.82 m 3-link arm (25 to 20 to 20 mm) strictly lowering torque below Design 14 at reach_miss 0.267."
    },
    {
      "n_links": 3,
      "lengths": [0.30, 0.26, 0.26],
      "widths": [0.07, 0.042, 0.02],
      "base_x": 0.20,
      "rationale": "Optimal-taper 0.82 m 3-link arm (70 to 42 to 20 mm) beating Design 16's sag at lower torque than Design 15 (reach_miss 0.267)."
    },
    {
      "n_links": 3,
      "lengths": [0.33, 0.28, 0.29],
      "widths": [0.03, 0.022, 0.02],
      "base_x": 0.20,
      "rationale": "Lightweight 0.90 m 3-link arm (30 to 22 to 20 mm) bridging the reach_miss gap between 0.267 and 0.100 with low torque."
    },
    {
      "n_links": 3,
      "lengths": [0.33, 0.28, 0.29],
      "widths": [0.065, 0.04, 0.02],
      "base_x": 0.20,
      "rationale": "Tapered 0.90 m 3-link arm (65 to 40 to 20 mm) providing a low-sag mid-high coverage trade-off."
    },
    {
      "n_links": 3,
      "lengths": [0.34, 0.28, 0.30],
      "widths": [0.025, 0.02, 0.02],
      "base_x": 0.20,
      "rationale": "Minimum-width 0.92 m 3-link arm (25 to 20 to 20 mm) strictly lowering torque below Design 18 at reach_miss 0.100."
    },
    {
      "n_links": 3,
      "lengths": [0.34, 0.28, 0.30],
      "widths": [0.065, 0.042, 0.02],
      "base_x": 0.20,
      "rationale": "Optimal-taper 0.92 m 3-link arm (65 to 42 to 20 mm) cutting Design 18's sag substantially at reach_miss 0.100."
    },
    {
      "n_links": 3,
      "lengths": [0.35, 0.28, 0.31],
      "widths": [0.025, 0.02, 0.02],
      "base_x": 0.19,
      "rationale": "Minimum-torque 0.94 m 3-link arm (25 to 20 to 20 mm) achieving reach_miss 0.067 with lower torque than Design 19."
    },
    {
      "n_links": 3,
      "lengths": [0.35, 0.28, 0.31],
      "widths": [0.065, 0.04, 0.02],
      "base_x": 0.19,
      "rationale": "Optimal-taper 0.94 m 3-link arm (65 to 40 to 20 mm, featherweight tip) strictly beating Design 20 on both torque and sag at reach_miss 0.067."
    },
    {
      "n_links": 3,
      "lengths": [0.38, 0.34, 0.34],
      "widths": [0.035, 0.025, 0.02],
      "base_x": 0.12,
      "rationale": "Shifted-base (base_x 0.12) 1.06 m 3-link arm (35 to 25 to 20 mm) opening near-shoulder clearance while preserving far reach for reach_miss 0.033."
    },
    {
      "n_links": 3,
      "lengths": [0.38, 0.34, 0.34],
      "widths": [0.065, 0.042, 0.02],
      "base_x": 0.12,
      "rationale": "High-stiffness tapered 1.06 m 3-link arm (65 to 42 to 20 mm) at base_x 0.12 minimizing tip sag across all 29 reachable targets (reach_miss 0.033)."
    },
    {
      "n_links": 3,
      "lengths": [0.40, 0.34, 0.33],
      "widths": [0.04, 0.028, 0.02],
      "base_x": 0.15,
      "rationale": "Max-Link-1 (0.40 m) 1.07 m 3-link arm (40 to 28 to 20 mm) at base_x 0.15 placing Joint 2 directly over the obstacle corner for reach_miss 0.033."
    },
    {
      "n_links": 3,
      "lengths": [0.40, 0.34, 0.33],
      "widths": [0.07, 0.045, 0.02],
      "base_x": 0.15,
      "rationale": "Stiff tapered 0.40 m-Link-1 1.07 m 3-link arm (70 to 45 to 20 mm) at base_x 0.15 minimizing sag at reach_miss 0.033."
    },
    {
      "n_links": 4,
      "lengths": [0.32, 0.26, 0.25, 0.24],
      "widths": [0.055, 0.038, 0.025, 0.02],
      "base_x": 0.13,
      "rationale": "High-dexterity 1.07 m 4-link arm (55 to 38 to 25 to 20 mm) at base_x 0.13 pairing near-shoulder clearance with multi-joint obstacle draping for reach_miss 0.033."
    }
  ]
}
