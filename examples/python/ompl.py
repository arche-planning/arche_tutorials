"""Plan to a joint goal, then check the returned path against the same scene."""

import numpy as np

import arche
from _arm import arm

model, q = arm()
goal = q.copy()
goal[0] += 0.5
scene = arche.Scene().snapshot()
request = arche.PlanningRequest(model, q, [arche.JointGoal(goal)], seed=7, time_budget=2.0)
path = arche.create_planner("ompl/RRTConnect").plan(request, scene).path
np.testing.assert_allclose(path.q[:, -1], goal)
assert not arche.CollisionChecker(model, scene).check_path(path).in_collision
print("Waypoints:", path.q.shape[1])
