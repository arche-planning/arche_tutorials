"""Shared seven-joint fixture for the standalone tutorials."""

import os
from pathlib import Path

import numpy as np

import arche

# The test robots live in the arche source tree: src/arche next to src/arche_tutorials, or $ARCHE_SRC.
ROOT = Path(os.environ.get("ARCHE_SRC", Path(__file__).resolve().parents[3] / "arche"))
ROBOTS = ROOT / "arche_core/tests/fixtures/robots"


def arm():
    xml = (ROBOTS / "arche_planner_ompl__test_arm_planning__arm7.urdf").read_text()
    model = arche.RobotModel.from_urdf(xml)
    return model, np.array([0.0, 0.4, 0.0, -0.8, 0.0, 0.4, 0.0])
