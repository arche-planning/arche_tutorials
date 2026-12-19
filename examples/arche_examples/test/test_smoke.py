# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Arche Maintainers
"""The example clients import and build their goals without a running server."""

import math

from arche_examples import arm_only_demo, mobile_manipulator_demo
import pytest


@pytest.mark.parametrize('module', [arm_only_demo, mobile_manipulator_demo])
def test_entry_point_is_callable(module):
    """Each example exposes the main() its console script runs."""
    assert callable(module.main)


@pytest.mark.parametrize('module', [arm_only_demo, mobile_manipulator_demo])
def test_pose_goal_is_a_unit_quaternion(module):
    """The goal names a tip frame and carries a unit orientation."""
    goal = module._pose_goal()
    assert goal.tip_frame
    q = goal.pose.pose.orientation
    assert math.isclose(math.hypot(q.x, q.y, q.z, q.w), 1.0, abs_tol=1e-9)
