(0.45, 0.78, 0.45, 0.65, 0.98) — Direct refinement of #14; raises $x_4$ and $x_5$ to slash $f_3$ while holding $f_1 = 0.000$.(0.38, 0.72, 0.62, 0.70, 1.00) — Shifts weight from $x_1, x_2$ to $x_3, x_5$ with strong $x_4$ damping to hit $f_1 = 0.000$ at lower $f_2$ and $f_3$.(0.50, 0.68, 0.52, 0.75, 0.95) — Balanced upper-mid $(x_1, x_2, x_3)$ with high $x_4, x_5$ targeting $f_1 = 0.000$ and suppressed $f_3$.(0.32, 0.82, 0.55, 0.60, 0.95) — Exploits $x_2$'s steep $f_1$ reduction alongside maxed $x_5$ to reach $f_1 = 0.000$ with lower $f_2$.(0.34, 0.66, 0.58, 0.68, 0.92) — Refinement of #11 with higher $x_4, x_5$ to push $f_1$ below $0.100$ while lowering both $f_2$ and $f_3$.(0.26, 0.62, 0.62, 0.72, 0.90) — Lowers $x_1$ relative to #11 while boosting $x_4, x_5$ to improve $f_2$ and $f_3$ around $f_1 \approx 0.07\text{--}0.10$.(0.42, 0.56, 0.50, 0.65, 0.90) — Moderate $(x_1, x_2, x_3)$ with high $x_5$ and $x_4$ targeting $f_1 \approx 0.03\text{--}0.07$ at much lower $f_2$ than #16.(0.22, 0.54, 0.66, 0.70, 0.92) — Bridges #10 and #11 by trading excess $x_3$ for $x_2$ and $x_4$ to improve all three objectives.(0.30, 0.48, 0.52, 0.62, 0.88) — Improved midpoint compromise replacing #1 with higher $x_4, x_5$ and lower $x_1$ for better $f_1, f_2, f_3$.(0.18, 0.44, 0.72, 0.68, 0.90) — Refinement of #10 with higher $x_2, x_4$ and lower $x_3$ to cut $f_3$ while improving $f_1$ and $f_2$.(0.24, 0.46, 0.45, 0.60, 0.85) — Targets the unpopulated $f_1 \approx 0.23\text{--}0.27$ region with low $f_2$ and strong $x_4, x_5$ suppression of $f_3$.(0.15, 0.42, 0.58, 0.65, 0.88) — Low-$x_1$, $x_3/x_5$-driven design filling the $f_1 \approx 0.27\text{--}0.33$ gap with low $f_2$ and $f_3$.(0.28, 0.36, 0.38, 0.58, 0.85) — Balanced low-mid $(x_1, x_2, x_3)$ with high $x_4, x_5$ targeting $f_1 \approx 0.33\text{--}0.37$ at minimal $f_2, f_3$.(0.16, 0.48, 0.32, 0.55, 0.82) — Dominates #8 by replacing costly $x_3, x_4$ excess with $x_5$ for lower $f_2$ and $f_3$ at $f_1 \approx 0.37\text{--}0.43$.(0.22, 0.34, 0.24, 0.55, 0.86) — Dominates #15 and #20 by swapping expensive $x_1$ for $x_2, x_3, x_5$ to lower $f_2$ and $f_3$ at $f_1 \approx 0.43\text{--}0.47$.(0.12, 0.30, 0.22, 0.45, 0.82) — Targets $f_1 \approx 0.53\text{--}0.57$ with low $f_2$ and $f_3$, bridging #15 and #12.(0.05, 0.26, 0.24, 0.35, 0.80) — Cuts $x_4$ from #4's wasteful $1.00$ to $0.35$ while leveraging $x_2, x_5$ to beat #4 and #12 on all objectives.(0.00, 0.18, 0.22, 0.20, 0.78) — Low-$f_2$ compromise around $f_1 \approx 0.67\text{--}0.73$ avoiding $x_4$ overhead when $x_1 = 0$.(0.00, 0.15, 0.00, 0.00, 0.65) — Uses $x_2$ and $x_5$ alone with $x_1 = x_3 = x_4 = 0$ to hit $f_1 \approx 0.73\text{--}0.77$ at very low $f_2$ and $f_3$.(0.00, 0.00, 0.00, 0.00, 0.50) — Minimal perturbation from the origin along $x_5$ alone to fill the $f_1 \in (0.73, 1.00)$ gap and suppress $f_3$ below #2.JSON{
  "designs": [
    {
      "x1": 0.45,
      "x2": 0.78,
      "x3": 0.45,
      "x4": 0.65,
      "x5": 0.98,
      "rationale": "Direct refinement of #14; raises x4 and x5 to slash f3 while holding f1 = 0.000."
    },
    {
      "x1": 0.38,
      "x2": 0.72,
      "x3": 0.62,
      "x4": 0.7,
      "x5": 1.0,
      "rationale": "Shifts weight from x1, x2 to x3, x5 with strong x4 damping to hit f1 = 0.000 at lower f2 and f3."
    },
    {
      "x1": 0.5,
      "x2": 0.68,
      "x3": 0.52,
      "x4": 0.75,
      "x5": 0.95,
      "rationale": "Balanced upper-mid (x1, x2, x3) with high x4, x5 targeting f1 = 0.000 and suppressed f3."
    },
    {
      "x1": 0.32,
      "x2": 0.82,
      "x3": 0.55,
      "x4": 0.6,
      "x5": 0.95,
      "rationale": "Exploits x2's steep f1 reduction alongside maxed x5 to reach f1 = 0.000 with lower f2."
    },
    {
      "x1": 0.34,
      "x2": 0.66,
      "x3": 0.58,
      "x4": 0.68,
      "x5": 0.92,
      "rationale": "Refinement of #11 with higher x4, x5 to push f1 below 0.100 while lowering both f2 and f3."
    },
    {
      "x1": 0.26,
      "x2": 0.62,
      "x3": 0.62,
      "x4": 0.72,
      "x5": 0.9,
      "rationale": "Lowers x1 relative to #11 while boosting x4, x5 to improve f2 and f3 around f1 ~ 0.07-0.10."
    },
    {
      "x1": 0.42,
      "x2": 0.56,
      "x3": 0.5,
      "x4": 0.65,
      "x5": 0.9,
      "rationale": "Moderate (x1, x2, x3) with high x5 and x4 targeting f1 ~ 0.03-0.07 at much lower f2 than #16."
    },
    {
      "x1": 0.22,
      "x2": 0.54,
      "x3": 0.66,
      "x4": 0.7,
      "x5": 0.92,
      "rationale": "Bridges #10 and #11 by trading excess x3 for x2 and x4 to improve all three objectives."
    },
    {
      "x1": 0.3,
      "x2": 0.48,
      "x3": 0.52,
      "x4": 0.62,
      "x5": 0.88,
      "rationale": "Improved midpoint compromise replacing #1 with higher x4, x5 and lower x1 for better f1, f2, f3."
    },
    {
      "x1": 0.18,
      "x2": 0.44,
      "x3": 0.72,
      "x4": 0.68,
      "x5": 0.9,
      "rationale": "Refinement of #10 with higher x2, x4 and lower x3 to cut f3 while improving f1 and f2."
    },
    {
      "x1": 0.24,
      "x2": 0.46,
      "x3": 0.45,
      "x4": 0.6,
      "x5": 0.85,
      "rationale": "Targets the unpopulated f1 ~ 0.23-0.27 region with low f2 and strong x4, x5 suppression of f3."
    },
    {
      "x1": 0.15,
      "x2": 0.42,
      "x3": 0.58,
      "x4": 0.65,
      "x5": 0.88,
      "rationale": "Low-x1, x3/x5-driven design filling the f1 ~ 0.27-0.33 gap with low f2 and f3."
    },
    {
      "x1": 0.28,
      "x2": 0.36,
      "x3": 0.38,
      "x4": 0.58,
      "x5": 0.85,
      "rationale": "Balanced low-mid (x1, x2, x3) with high x4, x5 targeting f1 ~ 0.33-0.37 at minimal f2, f3."
    },
    {
      "x1": 0.16,
      "x2": 0.48,
      "x3": 0.32,
      "x4": 0.55,
      "x5": 0.82,
      "rationale": "Dominates #8 by replacing costly x3, x4 excess with x5 for lower f2 and f3 at f1 ~ 0.37-0.43."
    },
    {
      "x1": 0.22,
      "x2": 0.34,
      "x3": 0.24,
      "x4": 0.55,
      "x5": 0.86,
      "rationale": "Dominates #15 and #20 by swapping expensive x1 for x2, x3, x5 to lower f2 and f3 at f1 ~ 0.43-0.47."
    },
    {
      "x1": 0.12,
      "x2": 0.3,
      "x3": 0.22,
      "x4": 0.45,
      "x5": 0.82,
      "rationale": "Targets f1 ~ 0.53-0.57 with low f2 and f3, bridging #15 and #12."
    },
    {
      "x1": 0.05,
      "x2": 0.26,
      "x3": 0.24,
      "x4": 0.35,
      "x5": 0.8,
      "rationale": "Cuts x4 from #4's wasteful 1.00 to 0.35 while leveraging x2, x5 to beat #4 and #12 on all objectives."
    },
    {
      "x1": 0.0,
      "x2": 0.18,
      "x3": 0.22,
      "x4": 0.2,
      "x5": 0.78,
      "rationale": "Low-f2 compromise around f1 ~ 0.67-0.73 avoiding x4 overhead when x1 = 0."
    },
    {
      "x1": 0.0,
      "x2": 0.15,
      "x3": 0.0,
      "x4": 0.0,
      "x5": 0.65,
      "rationale": "Uses x2 and x5 alone with x1 = x3 = x4 = 0 to hit f1 ~ 0.73-0.77 at very low f2 and f3."
    },
    {
      "x1": 0.0,
      "x2": 0.0,
      "x3": 0.0,
      "x4": 0.0,
      "x5": 0.5,
      "rationale": "Minimal perturbation from the origin along x5 alone to fill the f1 in (0.73, 1.00) gap and suppress f3 below #2."
    }
  ]
}
