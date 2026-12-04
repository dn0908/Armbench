I’m assuming a common structure for 3-objective test problems (DTLZ/WFG style). There, two “position” variables (x1, x2) decide where a point sits on the trade-off surface. The remaining “distance” variables (x3–x5) decide how close it sits to the front, and they are usually optimal at a fixed value, most often 0.5.

So 16 points keep x3–x5 = 0.5 and spread x1 and x2 evenly over the unit square: corners, edge midpoints, centre, and interior points. The other 4 points set x3–x5 = 0 as a hedge, in case the problem is ZDT-like and the optimal distance values are 0 instead.

Rationales

(0, 0): Corner of the position space, likely an extreme point favouring one objective.
(1, 0): Corner, likely an extreme favouring a different objective.
(0, 1): Corner, a third extreme point.
(1, 1): Corner, which can collapse to an extreme or edge in DTLZ-type mappings.
(0.5, 0): Edge midpoint, a two-objective trade-off along a boundary.
(0.5, 1): Edge midpoint on the opposite boundary.
(0, 0.5): Edge midpoint on the left boundary.
(1, 0.5): Edge midpoint on the right boundary.
(0.5, 0.5): Centre, a balanced compromise among all three objectives.
(0.25, 0.25): Interior point, compromise leaning toward the (0,0) extreme.
(0.75, 0.25): Interior point, compromise leaning toward the (1,0) extreme.
(0.25, 0.75): Interior point, compromise leaning toward the (0,1) extreme.
(0.75, 0.75): Interior point, compromise leaning toward the (1,1) region.
(0.5, 0.25): Fills the gap between the centre and the bottom edge.
(0.25, 0.5): Fills the gap between the centre and the left edge.
(0.75, 0.5): Fills the gap between the centre and the right edge.
(0, 0), tail 0: Hedge in case the distance variables are optimal at 0, extreme point.
(1, 0), tail 0: Same hedge at another extreme.
(0, 1), tail 0: Same hedge at a third extreme.
(0.5, 0.5), tail 0: Same hedge at the balanced compromise.
json
{"designs": [
{"x1": 0.0, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Corner of position space; likely extreme point for one objective"},
{"x1": 1.0, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Corner; likely extreme favouring a different objective"},
{"x1": 0.0, "x2": 1.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Corner; third extreme point"},
{"x1": 1.0, "x2": 1.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Corner; may collapse to an extreme/edge in DTLZ-type mappings"},
{"x1": 0.5, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge midpoint; two-objective trade-off on a boundary"},
{"x1": 0.5, "x2": 1.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge midpoint on opposite boundary"},
{"x1": 0.0, "x2": 0.5, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge midpoint on left boundary"},
{"x1": 1.0, "x2": 0.5, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge midpoint on right boundary"},
{"x1": 0.5, "x2": 0.5, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Centre; balanced compromise among all three objectives"},
{"x1": 0.25, "x2": 0.25, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Interior compromise leaning to (0,0) extreme"},
{"x1": 0.75, "x2": 0.25, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Interior compromise leaning to (1,0) extreme"},
{"x1": 0.25, "x2": 0.75, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Interior compromise leaning to (0,1) extreme"},
{"x1": 0.75, "x2": 0.75, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Interior compromise leaning to (1,1) region"},
{"x1": 0.5, "x2": 0.25, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Fills gap between centre and bottom edge"},
{"x1": 0.25, "x2": 0.5, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Fills gap between centre and left edge"},
{"x1": 0.75, "x2": 0.5, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Fills gap between centre and right edge"},
{"x1": 0.0, "x2": 0.0, "x3": 0.0, "x4": 0.0, "x5": 0.0, "rationale": "Hedge: distance variables optimal at 0 (ZDT-like), extreme point"},
{"x1": 1.0, "x2": 0.0, "x3": 0.0, "x4": 0.0, "x5": 0.0, "rationale": "Hedge: zero distance variables at another extreme"},
{"x1": 0.0, "x2": 1.0, "x3": 0.0, "x4": 0.0, "x5": 0.0, "rationale": "Hedge: zero distance variables at third extreme"},
{"x1": 0.5, "x2": 0.5, "x3": 0.0, "x4": 0.0, "x5": 0.0, "rationale": "Hedge: zero distance variables at balanced compromise"}
]}
