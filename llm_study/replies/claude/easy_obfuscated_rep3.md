With no information about the function, I’m assuming the common structure of 3-objective test problems such as DTLZ1 and DTLZ2. In those problems, x1 and x2 set where a point sits along the trade-off surface, and x3–x5 only move points closer to or further from that surface. Their best value is usually the middle of the range, so I hold x3, x4 and x5 at 0.5 for all 20 points.

I then spread the points over (x1, x2) in a triangle-shaped pattern. Fewer x2 values are used as x1 grows, because in this kind of problem x2 matters less when x1 is near 1. This gives roughly even coverage of the front, including its corners and edges.

Rationales

(0, 0): corner point where one objective is at its best.
(0, 0.25): edge between two objectives with x1 at its minimum.
(0, 0.5): middle of the x1 = 0 edge.
(0, 0.75): edge point leaning toward the second objective.
(0, 1): corner point where a second objective is at its best.
(0.2, 0): near the edge, leaning slightly toward f3.
(0.2, 0.25): inner point near the f1–f2 edge.
(0.2, 0.5): inner point with f1 and f2 balanced and low f3 weight.
(0.2, 0.75): inner point leaning toward the second objective.
(0.2, 1): edge point between f2 and f3.
(0.4, 0): edge between f1 and f3, about halfway up.
(0.4, 0.33): interior point with a balanced trade-off.
(0.4, 0.67): interior point, the mirror of point 12 in x2.
(0.4, 1): edge between f2 and f3, about halfway.
(0.6, 0): edge leaning toward the f3 extreme.
(0.6, 0.5): middle of the front, close to equal weighting of all three.
(0.6, 1): edge between f2 and f3, leaning toward f3.
(0.8, 0.25): near the f3 corner, tilted toward f1.
(0.8, 0.75): near the f3 corner, tilted toward f2.
(1, 0.5): corner point where f3 is at its best.
json
{"designs": [
{"x1": 0.0, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Corner point where one objective is at its best; distance variables held at the presumed optimum of 0.5"},
{"x1": 0.0, "x2": 0.25, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge between two objectives with x1 at its minimum"},
{"x1": 0.0, "x2": 0.5, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Middle of the x1=0 edge"},
{"x1": 0.0, "x2": 0.75, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge point leaning toward the second objective"},
{"x1": 0.0, "x2": 1.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Corner point where a second objective is at its best"},
{"x1": 0.2, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Near the edge, leaning slightly toward f3"},
{"x1": 0.2, "x2": 0.25, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Inner point near the f1-f2 edge"},
{"x1": 0.2, "x2": 0.5, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Inner point with f1 and f2 balanced and low f3 weight"},
{"x1": 0.2, "x2": 0.75, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Inner point leaning toward the second objective"},
{"x1": 0.2, "x2": 1.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge point between f2 and f3"},
{"x1": 0.4, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge between f1 and f3, about halfway up"},
{"x1": 0.4, "x2": 0.33, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Interior point with a balanced trade-off"},
{"x1": 0.4, "x2": 0.67, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Interior point, mirror of the previous one in x2"},
{"x1": 0.4, "x2": 1.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge between f2 and f3, about halfway"},
{"x1": 0.6, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge leaning toward the f3 extreme"},
{"x1": 0.6, "x2": 0.5, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Middle of the front, close to equal weighting of all three objectives"},
{"x1": 0.6, "x2": 1.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Edge between f2 and f3, leaning toward f3"},
{"x1": 0.8, "x2": 0.25, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Near the f3 corner, tilted toward f1"},
{"x1": 0.8, "x2": 0.75, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Near the f3 corner, tilted toward f2"},
{"x1": 1.0, "x2": 0.5, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Corner point where f3 is at its best"}
]}
