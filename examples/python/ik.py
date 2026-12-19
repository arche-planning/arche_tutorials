"""Move the tool 2 cm while preserving orientation."""

import numpy as np

import arche
from _arm import arm

model, q = arm()
kin = arche.Kinematics(model)
kin.update(q)
target = kin.frame_pose("tip").copy()
target[0, 3] += 0.02
solution = arche.Clik(model).solve("tip", target, q, rng_seed=7)[0]
kin.update(solution.q)
np.testing.assert_allclose(kin.frame_pose("tip"), target, atol=1e-3)
print("Joint solution:", solution.q)
