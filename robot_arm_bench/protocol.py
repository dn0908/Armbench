"""Frozen evaluation protocol (notes item 2). Decide here, before large runs;
do not change after looking at results.

Normalisation : per regime, ideal / nadir from 3000 random designs
                (seed 999), stored in results/<regime>_bounds.npy.
                ideal = (0, 0.9*min torque, 0.9*min sag);
                nadir = (1, 90th pct torque, 90th pct sag).
Reference pts : HV is reported at three reference points in normalised
                space. 1.1 is primary; 1.0 only credits designs inside the
                nadir box (tight); 1.5 rewards extreme trade-offs.
Budget grid   : HV is read out at these true-simulation counts. 500 is in
                the plan but needs longer runs than the 200-sim runs so far.
Seeds         : test seeds 0-9 for every reported number; tuning seeds
                100-104 are only for tuning baselines (no leakage).
Budget units  : (a) true simulator evaluations, (b) wall-clock including
                surrogate / acquisition / generator compute.

Metrics (DEFINITION frozen 2026-11-19, see DEVIATIONS.md; the reference front is NOT frozen):
  primary    : HV gap = 1 - HV(run) / HV(reference front), same normalisation and reference
               point (PRIMARY_REF) as raw HV. Reference front = non-dominated set of the UNION of every
               evaluated design of every method, seed and budget on that instance (library, tuned,
               ablation and LLM arms included), in normalised space.
  secondary  : IGD+ to the same reference front (Ishibuchi et al. 2015).
  raw HV     : kept at all three REFS and reported next to the gap.
  dropped    : log-normalised HV (sensitivity check only, not reported as a metric).
  Reference-front rebuild: ONCE, at the end of Phase 4 after all methods including the LLM arms have
               run; every gap / IGD+ is recomputed from the saved raw runs at that point. Until then,
               gaps computed from partial pools are provisional and must be labelled as such.
"""
import numpy as np

REFS = {"ref1.0": np.full(3, 1.0), "ref1.1": np.full(3, 1.1), "ref1.5": np.full(3, 1.5)}
PRIMARY_REF = "ref1.1"
METRICS = {"primary": "hv_gap_union_front", "secondary": "igd_plus_union_front", "raw": "hv_at_REFS"}
REFERENCE_FRONT_REBUILD = "once, end of Phase 4 (after all methods incl. LLM arms)"
BUDGET_GRID = [50, 100, 200, 500]
TEST_SEEDS = list(range(10))
TUNING_SEEDS = list(range(100, 105))
BOUNDS_N, BOUNDS_SEED = 3000, 999
# simulator costs (seconds per evaluation) used to project wall-clock budgets:
# toy evaluator (~0.02 s), fast MuJoCo design check, contact-rich grasp trials
PROJECTED_SIM_COSTS = [0.02, 1.0, 30.0]


# ---- MuJoCo regimes: design-variable bounds and normalisation FROZEN 2026-11-20 (Checkpoint 2 approved; DEVIATIONS.md).
# Normalisation: BOUNDS_N random designs, seed BOUNDS_SEED, invalid designs excluded (scripts/freeze_mj_bounds.py).
# Files: configs/frozen/<regime>_bounds.{npy,json} (json also holds the frozen xl/xu); values copied here as the authority.
MJ_BOUNDS = {
    "easy_mj": dict(ideal=[0.0, 3.748016, 0.518724], nadir=[1.0, 26.892321, 9.297156], invalid_share=0.0000),
    "medium_mj": dict(ideal=[0.0, 0.049237, 0.035075], nadir=[1.0, 30.034696, 20.23286], invalid_share=0.0027),
    "spatial": dict(ideal=[0.0, 4.525465, 0.500068], nadir=[1.0, 54.666268, 14.092134], invalid_share=0.0720),
    "gripper": dict(ideal=[0.0, 154.256269, 59.422321], nadir=[1.0, 400.051402, 147.218451], invalid_share=0.0000),
}
MJ_BOUNDS_FROZEN = True
