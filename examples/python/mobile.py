"""Integrate planar base motion without treating yaw as a scalar in q."""

import numpy as np

import arche
from _arm import ROBOTS

xml = (ROBOTS / "arche_ik_pinocchio__test_clik__mobile_arm.urdf").read_text()
model = arche.RobotModel.from_urdf(xml, base_type="planar_se2")
start = model.neutral_configuration()
delta = np.zeros(model.nv)
delta[:3] = [0.25, 0.0, np.pi / 4]
end = model.integrate(start, delta)
np.testing.assert_allclose(model.difference(start, end), delta, atol=1e-12)
print("Base [x, y, cos(yaw), sin(yaw)]:", end[:4])
