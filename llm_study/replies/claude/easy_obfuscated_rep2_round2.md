The data suggest the following, and the new points are chosen on that basis:

x1 + x2 drives the main trade-off. As the sum rises, f1 falls (it reaches 0 at a sum of about 1.5) while f2 and f3 rise.
The split between x1 and x2 trades f2 against f3. x1 pushes f2 up more; x2 pushes f3 up more.
x3–x5 are not plain distance variables. At x1 = x2 = 0, setting them to 0 lowered f2 and f3 but raised f1. At x1 + x2 = 1, setting them to 0 was dominated. Values between 0 and 0.5 and above 0.5 are untested, and so is each variable's separate effect.

Each point below is written as (x1, x2 | x3, x4, x5).

Rationales

(0, 0 | 0.25, 0.25, 0.25): x3–x5 halfway between points 17 and 1; may fill the gap in that f1–f2/f3 trade-off.
(0, 0 | 0.75, 0.75, 0.75): tests x3–x5 above 0.5 at the low-f2 corner.
(0, 0 | 1, 1, 1): x3–x5 at the upper extreme, to see whether f1 keeps dropping.
(0, 0 | 0, 0.5, 0.5): isolates the effect of x3.
(0, 0 | 0.5, 0, 0.5): isolates the effect of x4.
(0, 0 | 0.5, 0.5, 0): isolates the effect of x5.
(0.1, 0.1 | 0.25, 0.25, 0.25): low x1 + x2 with intermediate x3–x5, filling the region around point 17.
(0.25, 0 | 0.5, 0.5, 0.5): x1 + x2 = 0.25, x1-heavy, between points 1 and 5/7.
(0, 0.25 | 0.5, 0.5, 0.5): x1 + x2 = 0.25, x2-heavy, which favours f2.
(0.15, 0.1 | 0.5, 0.5, 0.5): x1 + x2 = 0.25, balanced split.
(0.5, 0.5 | 0.75, 0.75, 0.75): tests higher x3–x5 at x1 + x2 = 1 for lower f1.
(0.75, 0.5 | 0.75, 0.75, 0.75): higher x3–x5 near the f1 = 0 region, hoping for lower f2 and f3.
(0.6, 0.6 | 0.5, 0.5, 0.5): x1 + x2 = 1.2, between f1 = 0.2 and f1 = 0.133.
(0.7, 0.7 | 0.5, 0.5, 0.5): x1 + x2 = 1.4, looking for f1 ≈ 0 at lower f2 and f3 than point 13.
(0.8, 0.55 | 0.5, 0.5, 0.5): x1 + x2 = 1.35, x1-heavy, aiming for the cheapest f3 with near-zero f1.
(0.4, 0.35 | 0.5, 0.5, 0.5): x1 + x2 = 0.75, balanced split.
(0.6, 0.15 | 0.5, 0.5, 0.5): x1 + x2 = 0.75, x1-heavy, giving the f3-favouring side.
(0.15, 0.6 | 0.5, 0.5, 0.5): x1 + x2 = 0.75, x2-heavy, giving the f2-favouring side.
(0.1, 0 | 0.1, 0.1, 0.1): small step from point 17, refining the extreme with lowest f2 and f3.
(0.25, 0.25 | 0.25, 0.25, 0.25): x1 + x2 = 0.5 with intermediate x3–x5, between point 10 and the x3–x5 = 0 points.
json
{"designs": [
{"x1": 0.0, "x2": 0.0, "x3": 0.25, "x4": 0.25, "x5": 0.25, "rationale": "x3-x5 halfway between points 17 and 1; fill f1 vs f2/f3 gap"},
{"x1": 0.0, "x2": 0.0, "x3": 0.75, "x4": 0.75, "x5": 0.75, "rationale": "Test x3-x5 above 0.5 at low-f2 corner"},
{"x1": 0.0, "x2": 0.0, "x3": 1.0, "x4": 1.0, "x5": 1.0, "rationale": "x3-x5 at upper extreme; check whether f1 keeps dropping"},
{"x1": 0.0, "x2": 0.0, "x3": 0.0, "x4": 0.5, "x5": 0.5, "rationale": "Isolate effect of x3"},
{"x1": 0.0, "x2": 0.0, "x3": 0.5, "x4": 0.0, "x5": 0.5, "rationale": "Isolate effect of x4"},
{"x1": 0.0, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.0, "rationale": "Isolate effect of x5"},
{"x1": 0.1, "x2": 0.1, "x3": 0.25, "x4": 0.25, "x5": 0.25, "rationale": "Low x1+x2 with intermediate x3-x5, fill region near point 17"},
{"x1": 0.25, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "x1+x2=0.25, x1-heavy, between points 1 and 5/7"},
{"x1": 0.0, "x2": 0.25, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "x1+x2=0.25, x2-heavy (favours f2)"},
{"x1": 0.15, "x2": 0.1, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "x1+x2=0.25, balanced split"},
{"x1": 0.5, "x2": 0.5, "x3": 0.75, "x4": 0.75, "x5": 0.75, "rationale": "Higher x3-x5 at x1+x2=1, testing for lower f1"},
{"x1": 0.75, "x2": 0.5, "x3": 0.75, "x4": 0.75, "x5": 0.75, "rationale": "Higher x3-x5 near f1=0 region, hoping for lower f2/f3"},
{"x1": 0.6, "x2": 0.6, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "x1+x2=1.2, between f1=0.2 and f1=0.133"},
{"x1": 0.7, "x2": 0.7, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "x1+x2=1.4, seek f1~0 at lower f2/f3 than s=1.5"},
{"x1": 0.8, "x2": 0.55, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "x1+x2=1.35, x1-heavy for cheapest f3 with near-zero f1"},
{"x1": 0.4, "x2": 0.35, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "x1+x2=0.75, balanced split"},
{"x1": 0.6, "x2": 0.15, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "x1+x2=0.75, x1-heavy (f3-favouring side)"},
{"x1": 0.15, "x2": 0.6, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "x1+x2=0.75, x2-heavy (f2-favouring side)"},
{"x1": 0.1, "x2": 0.0, "x3": 0.1, "x4": 0.1, "x5": 0.1, "rationale": "Small step from point 17, refine lowest f2/f3 extreme"},
{"x1": 0.25, "x2": 0.25, "x3": 0.25, "x4": 0.25, "x5": 0.25, "rationale": "x1+x2=0.5 with intermediate x3-x5, between point 10 and x3-x5=0 points"}
]}
