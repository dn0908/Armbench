A few patterns in your data shaped the new points:

f1 vs. f2 and f3: raising x1 and x2 lowers f1 but raises f2 and f3, so f2 and f3 move together and both conflict with f1.
x1 vs. x2: at a similar f1, a higher x1 favours f3 (point 3) and a higher x2 favours f2 (point 2).
x3–x5: these are not plain distance variables. Setting them to 0 traded f1 for f2 at the low end (point 15). Moving x3 up and x4 down reached f1 = 0 at a smaller x1 + x2 (point 19), and the reverse lowered f2 and f3 (point 20).
x5: its effect has not been isolated yet.
Gaps on the front: f1 between 0.7 and 1.0 at the low-f2 end, and f1 = 0 reached as cheaply as possible in f2 and f3.
(0.6, 0.6, 0.5, 0.5, 0.5): find where f1 first hits 0 with less f2 and f3 than point 11.
(0.6, 0.4, 0.7, 0.3, 0.5): use high x3 and low x4 to reach f1 = 0 at a lower x1 + x2.
(0.5, 0.5, 0.7, 0.3, 0.5): the centre with x3 and x4 shifted in the same direction.
(0.4, 0.4, 0.9, 0.1, 0.5): push the x3/x4 shift further at a smaller x1 + x2.
(0, 0, 0.25, 0.25, 0.25): fill the gap between point 15 and point 1.
(0.1, 0, 0.5, 0.5, 0.5): fill between point 1 and the mid-f1 points.
(0, 0, 0.5, 0.5, 0): isolate x5 by setting it low.
(0, 0, 0.5, 0.5, 1): isolate x5 by setting it high.
(0.25, 0, 0.5, 0.5, 0.5): sits between points 1 and 6, a bias that should favour f3.
(0, 0.25, 0.5, 0.5, 0.5): sits between points 1 and 8, a bias that should favour f2.
(0.25, 0.25, 0.3, 0.7, 0.5): move point 10 toward point 20's x3/x4 pattern to lower f2 and f3.
(0.5, 0.5, 0.15, 0.85, 0.5): point 20's x3/x4 pattern at the centre.
(0.3, 0.3, 0.15, 0.85, 0.4): point 20's pattern with a smaller x1 + x2.
(0.1, 0.1, 0, 0, 0): small step up from point 15 to fill f1 between 0.7 and 1.0.
(0.25, 0, 0, 0, 0): variant of point 15 biased toward low f3.
(0, 0, 0, 0, 0.5): test whether x5 near 0 is what helped point 15.
(0.8, 0.3, 0.9, 0.2, 0.3): point 19 with x5 lowered, to test whether f3 improves.
(0.75, 0, 0.9, 0.1, 0.5): reach f1 = 0 with low x2 to keep f3 down.
(1, 0, 0.7, 0.3, 0.5): try to push point 3 to f1 = 0 while keeping its low f3.
(0.35, 0.15, 0.6, 0.4, 0.5): mid-front filler with a mild x3/x4 shift.
json
{"designs": [
{"x1": 0.6, "x2": 0.6, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Find where f1 first hits 0 with less f2/f3 than point 11"},
{"x1": 0.6, "x2": 0.4, "x3": 0.7, "x4": 0.3, "x5": 0.5, "rationale": "High x3/low x4 to reach f1=0 at lower x1+x2"},
{"x1": 0.5, "x2": 0.5, "x3": 0.7, "x4": 0.3, "x5": 0.5, "rationale": "Centre with x3/x4 shifted the same way"},
{"x1": 0.4, "x2": 0.4, "x3": 0.9, "x4": 0.1, "x5": 0.5, "rationale": "Push x3/x4 shift further at smaller x1+x2"},
{"x1": 0.0, "x2": 0.0, "x3": 0.25, "x4": 0.25, "x5": 0.25, "rationale": "Fill gap between point 15 and point 1"},
{"x1": 0.1, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Fill between point 1 and mid-f1 points"},
{"x1": 0.0, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.0, "rationale": "Isolate x5 effect (low)"},
{"x1": 0.0, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 1.0, "rationale": "Isolate x5 effect (high)"},
{"x1": 0.25, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Between points 1 and 6, biased to favour f3"},
{"x1": 0.0, "x2": 0.25, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Between points 1 and 8, biased to favour f2"},
{"x1": 0.25, "x2": 0.25, "x3": 0.3, "x4": 0.7, "x5": 0.5, "rationale": "Point 10 moved toward point 20's x3/x4 pattern"},
{"x1": 0.5, "x2": 0.5, "x3": 0.15, "x4": 0.85, "x5": 0.5, "rationale": "Point 20's x3/x4 pattern at the centre"},
{"x1": 0.3, "x2": 0.3, "x3": 0.15, "x4": 0.85, "x5": 0.4, "rationale": "Point 20's pattern at smaller x1+x2"},
{"x1": 0.1, "x2": 0.1, "x3": 0.0, "x4": 0.0, "x5": 0.0, "rationale": "Step up from point 15 to fill f1 between 0.7 and 1.0"},
{"x1": 0.25, "x2": 0.0, "x3": 0.0, "x4": 0.0, "x5": 0.0, "rationale": "Point 15 variant biased toward low f3"},
{"x1": 0.0, "x2": 0.0, "x3": 0.0, "x4": 0.0, "x5": 0.5, "rationale": "Test whether x5 near 0 is what helped point 15"},
{"x1": 0.8, "x2": 0.3, "x3": 0.9, "x4": 0.2, "x5": 0.3, "rationale": "Point 19 with lower x5, testing for better f3"},
{"x1": 0.75, "x2": 0.0, "x3": 0.9, "x4": 0.1, "x5": 0.5, "rationale": "Reach f1=0 with low x2 to keep f3 down"},
{"x1": 1.0, "x2": 0.0, "x3": 0.7, "x4": 0.3, "x5": 0.5, "rationale": "Push point 3 to f1=0 while keeping its low f3"},
{"x1": 0.35, "x2": 0.15, "x3": 0.6, "x4": 0.4, "x5": 0.5, "rationale": "Mid-front filler with mild x3/x4 shift"}
]}
