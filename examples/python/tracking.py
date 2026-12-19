"""Simulate Cartesian feedback by integrating each commanded velocity."""

import numpy as np

import arche
from _arm import arm

model, q = arm()
kin = arche.Kinematics(model)
kin.update(q)
target = kin.frame_pose("tip").copy()
target[0, 3] += 0.02
tracker = arche.CartesianTracker(model, "tip")
dt = 0.01
for i in range(100):
    tick = tracker.step(i * dt, dt, q, target)
    if tick.verdict != arche.ErrorCode.SUCCESS:
        raise RuntimeError(tick.verdict)
    q = model.integrate(q, dt * tick.v)
kin.update(q)
error = np.linalg.norm(kin.frame_pose("tip")[:3, 3] - target[:3, 3])
assert error < 0.02
print("Final position error (m):", error)
