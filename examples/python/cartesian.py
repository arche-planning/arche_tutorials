"""Plan a straight-line tool translation and inspect its waypoints."""

import numpy as np

import arche
from _arm import arm

model, q = arm()
kin = arche.Kinematics(model)
kin.update(q)
goal = kin.frame_pose("tip").copy()
goal[0, 3] += 0.03
request = arche.PlanningRequest(model, q, [arche.PoseGoal("tip", goal)], seed=7)
path = arche.create_planner("cartesian").plan(request, arche.Scene().snapshot()).path
for waypoint in path.q.T:
    kin.update(waypoint)
    print("Tool position:", kin.frame_pose("tip")[:3, 3])
np.testing.assert_allclose(kin.frame_pose("tip"), goal, atol=1e-3)
