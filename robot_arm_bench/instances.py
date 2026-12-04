"""Problem instances per regime (C1 regime map). Instance 0 = the headline instance already used in Phases 1-2.
Instance k >= 1 draws, deterministically from k:
  easy / easy_mj    : a new 30-target set (target_seed = k)
  medium / medium_mj: new targets and a new shelf-lip obstacle (x0 in [0.38, 0.55], width 0.10, height in [0.25, 0.45])
  spatial           : a new 30-target set in 3-D (obstacle layout fixed)
  gripper           : an object subset of 4 of the 6 primitives
Normalisation is per REGIME (frozen on instance 0, robot_arm_bench/protocol.py), shared by all instances of the regime.
Regime string for runs: "<regime>-i<k>" (k = 0 may be omitted).  get_problem("medium_mj-i3")."""
from __future__ import annotations
import numpy as np

REGIMES = ("easy", "medium", "easy_mj", "medium_mj", "spatial", "gripper", "gripper_slow")


def split(name):
    if "-i" in name:
        r, k = name.rsplit("-i", 1)
        return r, int(k)
    return name, 0


def get_problem(name):
    from robot_arm_bench import problems as P
    from robot_arm_bench.mujoco import arm, spatial, grasp
    r, k = split(name)
    base = {"easy": P.easy, "medium": P.medium, "easy_mj": arm.easy_mj, "medium_mj": arm.medium_mj,
            "spatial": spatial.spatial, "gripper": grasp.gripper, "gripper_slow": grasp.gripper_slow}[r]
    p = base()
    if k == 0:
        return p
    rng = np.random.default_rng(10_000 + k)
    if r in ("easy", "medium", "easy_mj", "medium_mj"):
        p.target_seed = k; p.targets = P._targets(k)
        if r.startswith("medium"):
            x0 = float(rng.uniform(0.38, 0.55)); z1 = float(rng.uniform(0.25, 0.45))
            p.obstacle = P.Obstacle(xmin=x0, xmax=x0 + 0.10, zmin=0.0, zmax=z1)
    elif r == "spatial":
        p.target_seed = k; p.targets = spatial._targets3(k)
    else:
        idx = sorted(rng.choice(len(grasp.OBJECTS), 4, replace=False).tolist())
        p.objects = tuple(grasp.OBJECTS[i] for i in idx)
    p.name = name
    return p
