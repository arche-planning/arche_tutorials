"""Compute a single G1 whole-body IK step with both ankles constrained."""

import numpy as np

import arche
from _arm import ROOT

assets = ROOT / "assets"
xml = (assets / "unitree_g1_description/urdf/g1_29dof_rev_1_0.urdf").read_text()
model = arche.RobotModel.from_urdf(xml, base_type="floating_se3", package_dirs=[str(assets)])
q = model.neutral_configuration()
kin = arche.Kinematics(model)
kin.update(q)
solver = arche.WholeBodyIk(model)
for side in ("left", "right"):
    ankle = f"{side}_ankle_roll_link"
    solver.add_task(arche.PoseTask(ankle, kin.frame_pose(ankle), mode=arche.PoseTaskMode.EQUALITY))
hand = "left_wrist_yaw_link"
goal = kin.frame_pose(hand).copy()
goal[0, 3] += 0.02
solver.add_task(arche.PoseTask(hand, goal))
solver.configure()
code, velocity = solver.step(q)
assert code == arche.ErrorCode.SUCCESS and np.linalg.norm(velocity) > 0
print("Simulated tangent velocity:", velocity)
