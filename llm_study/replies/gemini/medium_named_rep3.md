Design 1: Ultra-compact, moderately stiff 2-link arm placed at base_x = 0.08 m to minimize both shoulder torque (~5.2 N·m) and tip sag (~0.8 mm) on the close/front target cluster.

Design 2: Minimum-width (0.02 m) short 2-link arm optimizing pure static torque (~5.4 N·m) while covering the near-shoulder and front-of-obstacle targets.

Design 3: Stiff tapered 0.56 m 2-link arm balancing sub-1.5 mm tip deflection with low torque across the close, front, and high-mid target groups.

Design 4: Lightweight 0.60 m 2-link arm using minimum tube cross-sections and single-motor mass to extend reach into the upper-right workspace at ~6.9 N·m torque.

Design 5: Stiff tapered 0.64 m 2-link arm curbing beam bending across ~15 targets while keeping single-motor mass and low joint compliance.

Design 6: Minimum-width 0.68 m 2-link arm leveraging base_x = 0.10 m to capture mid-far targets with minimal gravitational torque (~8.0 N·m).

Design 7: Tapered 0.70 m 2-link arm trading a modest link-mass increase for low tip deflection (~2.3 mm) across ~19 reachable targets.

Design 8: Lightweight 0.75 m 2-link arm reaching past x = 0.85 m with only one 0.35 kg elbow motor to keep shoulder torque around 9.0 N·m.

Design 9: Stiff tapered 0.76 m 2-link arm minimizing cantilever bending while spanning the upper-right and mid-far workspace.

Design 10: Maximum-span (0.80 m) lightweight 2-link arm positioned at base_x = 0.10 m so close targets stay outside the 150° elbow-fold deadzone while capturing targets past x = 0.92 m.

Design 11: Maximum-span (0.80 m) stiff tapered 2-link arm minimizing sag (~3.2 mm) among 2-DOF designs that avoid the extra mass and compliance of a third motor.

Design 12: Compact minimum-width 3-link arm (0.80 m) gaining full shoulder-folding dexterity for (0.185, 0.112) and obstacle-overhang articulation at low torque (~11.3 N·m).

Design 13: Stiff tapered 0.83 m 3-link arm reducing beam sag (~3.6 mm) while articulating cleanly over (0.55, 0.35) to reach targets behind the obstacle.

Design 14: Lightweight 0.88 m 3-link arm placed at base_x = 0.18 m to cover ~27 targets—including deep behind-obstacle points—at low static torque (~12.6 N·m).

Design 15: Balanced tapered 0.89 m 3-link arm pairing proximal stiffness with a slender distal link to reach behind the obstacle with low sag (~4.1 mm).

Design 16: Minimum-width 0.93 m 3-link arm at base_x = 0.19 m engineered to reach all 29 unobstructed targets (reach_miss = 1/30) at the lowest possible shoulder torque (~13.4 N·m).

Design 17: Lightly tapered 0.95 m 3-link arm achieving full unobstructed target coverage while cutting tube bending deflection by ~65% for minimal added torque.

Design 18: Medium-tapered 0.97 m 3-link arm with a 0.33 m forearm that drops cleanly behind the obstacle to (0.703, 0.055) while reaching (0.998, 0.326).

Design 19: High-stiffness tapered 0.98 m 3-link arm optimizing section modulus vs. self-weight to minimize tip sag (~4.8 mm) across all 29 reachable targets.

Design 20: Generous-margin 1.01 m lightweight 3-link arm providing extra kinematic clearance over the obstacle corner for all 29 reachable targets at ~15.0 N·m torque.

Design 21: Generous-margin 1.01 m stiff tapered 3-link arm suppressing beam bending across an extended full-workspace reach envelope.

Design 22: Long-forearm (0.36 m distal link) stiff 3-link arm keeping the wrist joint well above z = 0.35 m when reaching the lowest behind-obstacle targets (0.700, 0.060) and (0.703, 0.055).

Design 23: High-rigidity (0.060 m root width) 0.98 m 3-link arm at base_x = 0.20 m maximizing flexural stiffness while shifting the workspace rightward toward the far-right targets.

Design 24: Lightweight 4-link arm (0.96 m, 0.02 m widths) providing redundant planar DOF for tight obstacle-clearance paths and compact folding at minimal structural mass.

Design 25: Stiff tapered 4-link arm (0.98 m) combining 4-DOF obstacle-avoidance dexterity across all 29 reachable targets with a tapered cross-section that curbs tube deflection.

JSON


{
  "designs": [
    {
      "n_links": 2,
      "lengths": [0.24, 0.20],
      "widths": [0.035, 0.028],
      "base_x": 0.08,
      "rationale": "Ultra-compact, moderately stiff 2-link arm placed at base_x = 0.08 m to minimize both shoulder torque and tip sag on the close/front target cluster."
    },
    {
      "n_links": 2,
      "lengths": [0.26, 0.22],
      "widths": [0.02, 0.02],
      "base_x": 0.10,
      "rationale": "Minimum-width short 2-link arm optimizing pure static torque while covering the near-shoulder and front-of-obstacle targets."
    },
    {
      "n_links": 2,
      "lengths": [0.30, 0.26],
      "widths": [0.045, 0.035],
      "base_x": 0.08,
      "rationale": "Stiff tapered 0.56 m 2-link arm balancing sub-1.5 mm tip deflection with low torque across the close, front, and high-mid target groups."
    },
    {
      "n_links": 2,
      "lengths": [0.32, 0.28],
      "widths": [0.02, 0.02],
      "base_x": 0.06,
      "rationale": "Lightweight 0.60 m 2-link arm using minimum tube cross-sections and single-motor mass to extend reach into the upper-right workspace."
    },
    {
      "n_links": 2,
      "lengths": [0.34, 0.30],
      "widths": [0.048, 0.036],
      "base_x": 0.08,
      "rationale": "Stiff tapered 0.64 m 2-link arm curbing beam bending across ~15 targets while keeping single-motor mass and low joint compliance."
    },
    {
      "n_links": 2,
      "lengths": [0.36, 0.32],
      "widths": [0.02, 0.02],
      "base_x": 0.10,
      "rationale": "Minimum-width 0.68 m 2-link arm leveraging base_x = 0.10 m to capture mid-far targets with minimal gravitational torque."
    },
    {
      "n_links": 2,
      "lengths": [0.37, 0.33],
      "widths": [0.042, 0.032],
      "base_x": 0.12,
      "rationale": "Tapered 0.70 m 2-link arm trading a modest link-mass increase for low tip deflection across ~19 reachable targets."
    },
    {
      "n_links": 2,
      "lengths": [0.40, 0.35],
      "widths": [0.02, 0.02],
      "base_x": 0.12,
      "rationale": "Lightweight 0.75 m 2-link arm reaching past x = 0.85 m with only one 0.35 kg elbow motor to keep shoulder torque low."
    },
    {
      "n_links": 2,
      "lengths": [0.40, 0.36],
      "widths": [0.050, 0.038],
      "base_x": 0.12,
      "rationale": "Stiff tapered 0.76 m 2-link arm minimizing cantilever bending while spanning the upper-right and mid-far workspace."
    },
    {
      "n_links": 2,
      "lengths": [0.40, 0.40],
      "widths": [0.022, 0.02],
      "base_x": 0.10,
      "rationale": "Maximum-span lightweight 2-link arm positioned at base_x = 0.10 m so close targets stay outside the 150-deg elbow-fold deadzone while capturing targets past x = 0.92 m."
    },
    {
      "n_links": 2,
      "lengths": [0.40, 0.40],
      "widths": [0.052, 0.040],
      "base_x": 0.10,
      "rationale": "Maximum-span stiff tapered 2-link arm minimizing sag among 2-DOF designs that avoid the extra mass and compliance of a third motor."
    },
    {
      "n_links": 3,
      "lengths": [0.28, 0.25, 0.27],
      "widths": [0.02, 0.02, 0.02],
      "base_x": 0.16,
      "rationale": "Compact minimum-width 3-link arm gaining full shoulder-folding dexterity and obstacle-overhang articulation at low torque."
    },
    {
      "n_links": 3,
      "lengths": [0.29, 0.26, 0.28],
      "widths": [0.045, 0.036, 0.028],
      "base_x": 0.16,
      "rationale": "Stiff tapered 0.83 m 3-link arm reducing beam sag while articulating cleanly over the obstacle corner to reach targets behind it."
    },
    {
      "n_links": 3,
      "lengths": [0.31, 0.28, 0.29],
      "widths": [0.02, 0.02, 0.02],
      "base_x": 0.18,
      "rationale": "Lightweight 0.88 m 3-link arm placed at base_x = 0.18 m to cover ~27 targets including deep behind-obstacle points at low static torque."
    },
    {
      "n_links": 3,
      "lengths": [0.31, 0.28, 0.30],
      "widths": [0.042, 0.034, 0.026],
      "base_x": 0.18,
      "rationale": "Balanced tapered 0.89 m 3-link arm pairing proximal stiffness with a slender distal link to reach behind the obstacle with low sag."
    },
    {
      "n_links": 3,
      "lengths": [0.32, 0.30, 0.31],
      "widths": [0.02, 0.02, 0.02],
      "base_x": 0.19,
      "rationale": "Minimum-width 0.93 m 3-link arm at base_x = 0.19 m engineered to reach all 29 unobstructed targets at the lowest possible shoulder torque."
    },
    {
      "n_links": 3,
      "lengths": [0.33, 0.30, 0.32],
      "widths": [0.032, 0.026, 0.022],
      "base_x": 0.19,
      "rationale": "Lightly tapered 0.95 m 3-link arm achieving full unobstructed target coverage while cutting tube bending deflection for minimal added torque."
    },
    {
      "n_links": 3,
      "lengths": [0.33, 0.31, 0.33],
      "widths": [0.042, 0.034, 0.026],
      "base_x": 0.19,
      "rationale": "Medium-tapered 0.97 m 3-link arm with a 0.33 m forearm that drops cleanly behind the obstacle to (0.703, 0.055) while reaching (0.998, 0.326)."
    },
    {
      "n_links": 3,
      "lengths": [0.33, 0.31, 0.34],
      "widths": [0.052, 0.042, 0.032],
      "base_x": 0.19,
      "rationale": "High-stiffness tapered 0.98 m 3-link arm optimizing section modulus vs. self-weight to minimize tip sag across all 29 reachable targets."
    },
    {
      "n_links": 3,
      "lengths": [0.35, 0.32, 0.34],
      "widths": [0.022, 0.02, 0.02],
      "base_x": 0.16,
      "rationale": "Generous-margin 1.01 m lightweight 3-link arm providing extra kinematic clearance over the obstacle corner for all 29 reachable targets."
    },
    {
      "n_links": 3,
      "lengths": [0.35, 0.32, 0.34],
      "widths": [0.055, 0.044, 0.034],
      "base_x": 0.16,
      "rationale": "Generous-margin 1.01 m stiff tapered 3-link arm suppressing beam bending across an extended full-workspace reach envelope."
    },
    {
      "n_links": 3,
      "lengths": [0.32, 0.29, 0.36],
      "widths": [0.050, 0.040, 0.030],
      "base_x": 0.18,
      "rationale": "Long-forearm stiff 3-link arm keeping the wrist joint well above z = 0.35 m when reaching the lowest behind-obstacle targets."
    },
    {
      "n_links": 3,
      "lengths": [0.34, 0.31, 0.33],
      "widths": [0.060, 0.048, 0.036],
      "base_x": 0.20,
      "rationale": "High-rigidity 0.98 m 3-link arm at base_x = 0.20 m maximizing flexural stiffness while shifting the workspace rightward toward the far-right targets."
    },
    {
      "n_links": 4,
      "lengths": [0.26, 0.25, 0.23, 0.22],
      "widths": [0.02, 0.02, 0.02, 0.02],
      "base_x": 0.18,
      "rationale": "Lightweight 4-link arm providing redundant planar DOF for tight obstacle-clearance paths and compact folding at minimal structural mass."
    },
    {
      "n_links": 4,
      "lengths": [0.27, 0.25, 0.24, 0.22],
      "widths": [0.048, 0.040, 0.032, 0.024],
      "base_x": 0.18,
      "rationale": "Stiff tapered 4-link arm combining 4-DOF obstacle-avoidance dexterity across all 29 reachable targets with a tapered cross-section that curbs tube deflection."
    }
  ]
}
