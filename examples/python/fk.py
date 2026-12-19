"""Compute the tool pose and geometric Jacobian in a bent arm posture."""

import arche
from _arm import arm

model, q = arm()
kin = arche.Kinematics(model)
kin.update(q)
print("Tool transform:\n", kin.frame_pose("tip"))
print("Jacobian:\n", kin.jacobian("tip"))
