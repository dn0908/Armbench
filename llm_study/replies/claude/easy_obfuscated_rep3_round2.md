What the data shows

f2 and f3 rise together as x1 and x2 increase, and f1 falls. So the main trade-off is f1 against the pair (f2, f3).
For a given f1, low x2 combined with high x1 gives lower f3 than the reverse. Point 18 (0.8, 0.25) reached f1 = 0.2 with the lowest f3 among the low-f1 points, and point 20 (1, 0.5) beat 17 and 19. The high-x1, low-x2 region is unexplored and looks promising.
x3–x5 were never varied, so their effect is unknown. I'll spend 8 points testing them one at a time around two good base points.

Rationales

(1.0, 0.0): unexplored corner; high x1 with low x2 may give low f1 at a lower f3 cost.
(1.0, 0.25): between point 20 and the new corner.
(0.8, 0.0): extends the promising area around point 18 toward x2 = 0.
(0.9, 0.1): fills in between points 18 and 1.
(0.7, 0.15): links point 15 to point 18 along the low-x2 band.
(0.6, 0.25): gap between points 15 and 16.
(0.3, 0.15): fills the interior between 7 and 15 for mid f1 values.
(0.1, 0.1): densifies the low-f2/f3 end near the origin.
(0.5, 0.4): fills between 12 and 16 in the mid-front.
(0.9, 0.4): fills between 18 and 20 in the low-f1 band.
(0.0, 0.1): adds resolution near the best-f2 extreme.
(0.3, 0.6): fills between 12 and 13.
Base (0, 0), x3 = 0.3: tests the effect of x3 alone at the best-f2 point.
Base (0, 0), x3 = 0.7: the other direction for x3.
Base (0, 0), x4 = 0.3: tests x4 alone.
Base (0, 0), x4 = 0.7: the other direction for x4.
Base (0, 0), x5 = 0.3: tests x5 alone.
Base (0, 0), x5 = 0.7: the other direction for x5.
Base (0.8, 0.25), x3–x5 = 0.4: tests their joint effect at the low-f1 end.
Base (0.8, 0.25), x3–x5 = 0.6: the other direction at the same base.
json
{"designs": [
{"x1": 1.0, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Unexplored corner; high x1 with low x2 may give low f1 at lower f3 cost"},
{"x1": 1.0, "x2": 0.25, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Between point 20 and the new corner"},
{"x1": 0.8, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Extends the promising area around point 18 toward x2=0"},
{"x1": 0.9, "x2": 0.1, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Fills between point 18 and the new corner"},
{"x1": 0.7, "x2": 0.15, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Links points 15 and 18 along the low-x2 band"},
{"x1": 0.6, "x2": 0.25, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Gap between points 15 and 16"},
{"x1": 0.3, "x2": 0.15, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Fills interior between 7 and 15 for mid f1 values"},
{"x1": 0.1, "x2": 0.1, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Densifies the low-f2/f3 end near the origin"},
{"x1": 0.5, "x2": 0.4, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Fills between 12 and 16 in the mid-front"},
{"x1": 0.9, "x2": 0.4, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Fills between 18 and 20 in the low-f1 band"},
{"x1": 0.0, "x2": 0.1, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "More resolution near the best-f2 extreme"},
{"x1": 0.3, "x2": 0.6, "x3": 0.5, "x4": 0.5, "x5": 0.5, "rationale": "Fills between 12 and 13"},
{"x1": 0.0, "x2": 0.0, "x3": 0.3, "x4": 0.5, "x5": 0.5, "rationale": "Tests x3 alone at the best-f2 point"},
{"x1": 0.0, "x2": 0.0, "x3": 0.7, "x4": 0.5, "x5": 0.5, "rationale": "Other direction for x3"},
{"x1": 0.0, "x2": 0.0, "x3": 0.5, "x4": 0.3, "x5": 0.5, "rationale": "Tests x4 alone"},
{"x1": 0.0, "x2": 0.0, "x3": 0.5, "x4": 0.7, "x5": 0.5, "rationale": "Other direction for x4"},
{"x1": 0.0, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.3, "rationale": "Tests x5 alone"},
{"x1": 0.0, "x2": 0.0, "x3": 0.5, "x4": 0.5, "x5": 0.7, "rationale": "Other direction for x5"},
{"x1": 0.8, "x2": 0.25, "x3": 0.4, "x4": 0.4, "x5": 0.4, "rationale": "Joint x3-x5 decrease at the low-f1 end"},
{"x1": 0.8, "x2": 0.25, "x3": 0.6, "x4": 0.6, "x5": 0.6, "rationale": "Joint x3-x5 increase at the low-f1 end"}
]}
