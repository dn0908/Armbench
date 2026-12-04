Key Takeaways from Simulation Data
Eliminate 4-link arms (n_links = 4): Designs #24 and #25 were completely dominated because the third 0.35 kg motor and fourth compliant joint (5000 N·m/rad) inflated both torque_Nm and sag_mm while shorter individual links reduced obstacle-overhang reach.

Sharp base-to-tip tapering beats uniform or mildly tapered tubes: Because joint compliance accounts for ~85–90% of tip sag on stiff arms, widening Link 1 toward 0.075–0.080 m (small lever arm, high bending moment) while keeping the distal link at 0.020 m (large lever arm, negligible bending moment) cuts both tube bending and distal gravitational torque.

Shift base_x forward (0.16–0.20 m): Placing the shoulder closer to the obstacle shortens the required reach to far-right and behind-obstacle targets without losing close targets, letting shorter, lighter, stiffer 2-link (0.80 m) and 3-link (0.96 m) arms achieve superior reach_miss at lower torque and sag.

Design Rationales
Design 1: Ultra-short (0.18 m) minimum-width 2-link arm at base_x = 0.17 m capturing the 3-target near-shoulder cluster at the global minimum torque (~2.15 N·m).

Design 2: Ultra-short (0.18 m) stiff-base ([0.065, 0.032]) 2-link arm at base_x = 0.17 m driving tip deflection down to ~0.08 mm across the 3-target close cluster.

Design 3: Compact (0.30 m) minimum-width 2-link arm at base_x = 0.16 m capturing 5 close/front targets (reach_miss ≈ 0.833) at ~3.65 N·m torque.

Design 4: Compact (0.30 m) stiff tapered 2-link arm at base_x = 0.16 m delivering ~0.24 mm sag across 5 close/front targets at ~3.85 N·m torque.

Design 5: Lightweight 0.40 m 2-link arm at base_x = 0.12 m matching Design #1's 6-target coverage (0.800) at ~4.85 N·m to strictly dominate #1 and #2 on torque.

Design 6: Stiff tapered 0.40 m 2-link arm at base_x = 0.12 m achieving ~5.15 N·m torque and ~0.46 mm sag to strictly dominate previous Design #1.

Design 7: Stiff tapered 0.52 m 2-link arm at base_x = 0.12 m strictly dominating previous Design #3 (0.733) with lower torque (~6.7 N·m) and lower sag (~0.78 mm).

Design 8: Stiff tapered 0.62 m 2-link arm shifted to base_x = 0.14 m to beat previous Design #5 (0.700) with ~8.2 N·m torque and ~1.05 mm sag.

Design 9: Lightweight 0.72 m 2-link arm shifted to base_x = 0.16 m to match Design #8's reach (0.667) at lower static shoulder torque (~9.15 N·m).

Design 10: High-stiffness tapered 0.74 m 2-link arm at base_x = 0.16 m cutting tip sag to ~1.55 mm while spanning the pre-obstacle and mid-high targets.

Design 11: Maximum-span (0.80 m) minimum-width 2-link arm shifted to base_x = 0.18 m to capture the (0.843, 0.409)–(0.879, 0.424)–(0.770, 0.625) cluster (reach_miss ≈ 0.500–0.533) at ~10.1 N·m.

Design 12: Moderately tapered 0.80 m 2-link arm at base_x = 0.18 m cutting sag in half (~2.5 mm) while maintaining expanded 2-DOF reach.

Design 13: Maximum-base-stiffness ([0.080, 0.036]) 0.80 m 2-link arm at base_x = 0.18 m driving sag below ~1.9 mm and strictly dominating previous Design #11.

Design 14: Short (0.74 m) minimum-width 3-link arm at base_x = 0.20 m bridging the gap between 2-link and 3-link fronts at ~10.6 N·m torque.

Design 15: Sharp-tapered ([0.068, 0.040, 0.020]) 0.74 m 3-link arm at base_x = 0.20 m delivering sub-3 mm sag (~2.85 mm) with 3-DOF folding dexterity.

Design 16: Lightweight 0.83 m 3-link arm shifted to base_x = 0.20 m to reach behind the obstacle (reach_miss ≈ 0.233–0.267) at ~11.9 N·m torque.

Design 17: Sharp-tapered ([0.072, 0.044, 0.020]) 0.83 m 3-link arm at base_x = 0.20 m strictly dominating previous Design #13 across reach, torque, and sag (~3.45 mm).

Design 18: Lightweight 0.91 m 3-link arm at base_x = 0.20 m achieving reach_miss ≈ 0.100 at ~13.2 N·m torque.

Design 19: High-stiffness tapered 0.91 m 3-link arm at base_x = 0.20 m achieving reach_miss ≈ 0.100 with ~4.15 mm tip sag.

Design 20: High-stiffness tapered ([0.075, 0.045, 0.020]) 0.93 m 3-link arm at base_x = 0.19 m matching Design #16's 0.067 reach while cutting sag to ~4.35 mm.

Design 21: Minimum-weight 0.96 m 3-link arm at base_x = 0.20 m targeting full 29/30 coverage (reach_miss = 0.033) at ~14.1 N·m torque.

Design 22: Minimum-width (0.020 m) 0.97 m 3-link arm at base_x = 0.19 m matching Design #18's proven 29/30 kinematics at ~14.25 N·m torque.

Design 23: Lightly tapered ([0.034, 0.024, 0.020]) 0.97 m full-coverage 3-link arm cutting Design #22's sag nearly in half (~6.4 mm) at ~14.6 N·m.

Design 24: Moderately tapered ([0.056, 0.036, 0.020]) 0.96 m full-coverage 3-link arm at base_x = 0.20 m strictly dominating previous Designs #18 and #19 (~14.9 N·m, ~4.85 mm).

Design 25: Extreme-tapered ([0.080, 0.048, 0.020]) 0.96 m full-coverage 3-link arm at base_x = 0.20 m minimizing distal mass to drive sag down to ~4.55 mm and strictly dominate Designs #19 and #23.

JSON


{
  "designs": [
    {
      "n_links": 2,
      "lengths": [0.10, 0.08],
      "widths": [0.020, 0.020],
      "base_x": 0.17,
      "rationale": "Ultra-short (0.18 m) minimum-width 2-link arm at base_x = 0.17 m capturing the 3-target near-shoulder cluster at minimal torque (~2.15 N*m)."
    },
    {
      "n_links": 2,
      "lengths": [0.10, 0.08],
      "widths": [0.065, 0.032],
      "base_x": 0.17,
      "rationale": "Ultra-short (0.18 m) stiff-base 2-link arm at base_x = 0.17 m driving tip deflection down to ~0.08 mm across the 3-target close cluster."
    },
    {
      "n_links": 2,
      "lengths": [0.16, 0.14],
      "widths": [0.020, 0.020],
      "base_x": 0.16,
      "rationale": "Compact (0.30 m) minimum-width 2-link arm at base_x = 0.16 m capturing 5 close/front targets at ~3.65 N*m torque."
    },
    {
      "n_links": 2,
      "lengths": [0.16, 0.14],
      "widths": [0.065, 0.032],
      "base_x": 0.16,
      "rationale": "Compact (0.30 m) stiff tapered 2-link arm at base_x = 0.16 m delivering ~0.24 mm sag across 5 close/front targets at ~3.85 N*m torque."
    },
    {
      "n_links": 2,
      "lengths": [0.22, 0.18],
      "widths": [0.020, 0.020],
      "base_x": 0.12,
      "rationale": "Lightweight 0.40 m 2-link arm at base_x = 0.12 m matching 6-target coverage at ~4.85 N*m to dominate earlier short 2-link designs on torque."
    },
    {
      "n_links": 2,
      "lengths": [0.22, 0.18],
      "widths": [0.060, 0.030],
      "base_x": 0.12,
      "rationale": "Stiff tapered 0.40 m 2-link arm at base_x = 0.12 m achieving ~5.15 N*m torque and ~0.46 mm sag across the 6-target front cluster."
    },
    {
      "n_links": 2,
      "lengths": [0.28, 0.24],
      "widths": [0.065, 0.032],
      "base_x": 0.12,
      "rationale": "Stiff tapered 0.52 m 2-link arm at base_x = 0.12 m covering 8 targets with lower torque (~6.7 N*m) and lower sag (~0.78 mm)."
    },
    {
      "n_links": 2,
      "lengths": [0.33, 0.29],
      "widths": [0.070, 0.034],
      "base_x": 0.14,
      "rationale": "Stiff tapered 0.62 m 2-link arm shifted to base_x = 0.14 m to cover 9 targets with ~8.2 N*m torque and ~1.05 mm sag."
    },
    {
      "n_links": 2,
      "lengths": [0.37, 0.35],
      "widths": [0.020, 0.020],
      "base_x": 0.16,
      "rationale": "Lightweight 0.72 m 2-link arm shifted to base_x = 0.16 m to reach 10+ targets at lower static shoulder torque (~9.15 N*m)."
    },
    {
      "n_links": 2,
      "lengths": [0.38, 0.36],
      "widths": [0.075, 0.035],
      "base_x": 0.16,
      "rationale": "High-stiffness tapered 0.74 m 2-link arm at base_x = 0.16 m cutting tip sag to ~1.55 mm while spanning pre-obstacle and mid-high targets."
    },
    {
      "n_links": 2,
      "lengths": [0.40, 0.40],
      "widths": [0.020, 0.020],
      "base_x": 0.18,
      "rationale": "Maximum-span (0.80 m) minimum-width 2-link arm shifted to base_x = 0.18 m to capture high post-obstacle targets at ~10.1 N*m torque."
    },
    {
      "n_links": 2,
      "lengths": [0.40, 0.40],
      "widths": [0.048, 0.026],
      "base_x": 0.18,
      "rationale": "Moderately tapered 0.80 m 2-link arm at base_x = 0.18 m cutting sag in half (~2.5 mm) while maintaining expanded 2-DOF reach."
    },
    {
      "n_links": 2,
      "lengths": [0.40, 0.40],
      "widths": [0.080, 0.036],
      "base_x": 0.18,
      "rationale": "Maximum-base-stiffness 0.80 m 2-link arm at base_x = 0.18 m driving sag below ~1.9 mm across the expanded 2-DOF workspace."
    },
    {
      "n_links": 3,
      "lengths": [0.25, 0.24, 0.25],
      "widths": [0.020, 0.020, 0.020],
      "base_x": 0.20,
      "rationale": "Short (0.74 m) minimum-width 3-link arm at base_x = 0.20 m bridging the gap between 2-link and 3-link fronts at ~10.6 N*m torque."
    },
    {
      "n_links": 3,
      "lengths": [0.25, 0.24, 0.25],
      "widths": [0.068, 0.040, 0.020],
      "base_x": 0.20,
      "rationale": "Sharp-tapered 0.74 m 3-link arm at base_x = 0.20 m delivering sub-3 mm sag (~2.85 mm) with 3-DOF folding dexterity."
    },
    {
      "n_links": 3,
      "lengths": [0.28, 0.26, 0.29],
      "widths": [0.020, 0.020, 0.020],
      "base_x": 0.20,
      "rationale": "Lightweight 0.83 m 3-link arm shifted to base_x = 0.20 m to reach behind the obstacle at ~11.9 N*m torque."
    },
    {
      "n_links": 3,
      "lengths": [0.28, 0.26, 0.29],
      "widths": [0.072, 0.044, 0.020],
      "base_x": 0.20,
      "rationale": "Sharp-tapered 0.83 m 3-link arm at base_x = 0.20 m improving reach, torque, and sag (~3.45 mm) over earlier 0.83 m 3-link designs."
    },
    {
      "n_links": 3,
      "lengths": [0.31, 0.29, 0.31],
      "widths": [0.020, 0.020, 0.020],
      "base_x": 0.20,
      "rationale": "Lightweight 0.91 m 3-link arm at base_x = 0.20 m achieving ~90% target coverage at ~13.2 N*m torque."
    },
    {
      "n_links": 3,
      "lengths": [0.31, 0.29, 0.31],
      "widths": [0.075, 0.045, 0.020],
      "base_x": 0.20,
      "rationale": "High-stiffness tapered 0.91 m 3-link arm at base_x = 0.20 m achieving ~90% target coverage with ~4.15 mm tip sag."
    },
    {
      "n_links": 3,
      "lengths": [0.32, 0.30, 0.31],
      "widths": [0.075, 0.045, 0.020],
      "base_x": 0.19,
      "rationale": "High-stiffness tapered 0.93 m 3-link arm at base_x = 0.19 m reaching 28/30 targets while cutting sag to ~4.35 mm."
    },
    {
      "n_links": 3,
      "lengths": [0.32, 0.30, 0.34],
      "widths": [0.020, 0.020, 0.020],
      "base_x": 0.20,
      "rationale": "Minimum-weight 0.96 m 3-link arm at base_x = 0.20 m targeting full 29/30 coverage at ~14.1 N*m torque."
    },
    {
      "n_links": 3,
      "lengths": [0.33, 0.31, 0.33],
      "widths": [0.020, 0.020, 0.020],
      "base_x": 0.19,
      "rationale": "Minimum-width 0.97 m 3-link arm at base_x = 0.19 m preserving full 29/30 target coverage at ~14.25 N*m torque."
    },
    {
      "n_links": 3,
      "lengths": [0.33, 0.31, 0.33],
      "widths": [0.034, 0.024, 0.020],
      "base_x": 0.19,
      "rationale": "Lightly tapered 0.97 m full-coverage 3-link arm cutting minimum-width sag nearly in half (~6.4 mm) at ~14.6 N*m."
    },
    {
      "n_links": 3,
      "lengths": [0.32, 0.30, 0.34],
      "widths": [0.056, 0.036, 0.020],
      "base_x": 0.20,
      "rationale": "Moderately tapered 0.96 m full-coverage 3-link arm at base_x = 0.20 m delivering ~14.9 N*m torque and ~4.85 mm sag across all 29 targets."
    },
    {
      "n_links": 3,
      "lengths": [0.32, 0.30, 0.34],
      "widths": [0.080, 0.048, 0.020],
      "base_x": 0.20,
      "rationale": "Extreme-tapered 0.96 m full-coverage 3-link arm at base_x = 0.20 m minimizing distal mass to drive sag down to ~4.55 mm across all 29 targets."
    }
  ]
}
