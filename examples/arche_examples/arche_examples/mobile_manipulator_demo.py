# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Arche Maintainers
"""
arche_examples/mobile_manipulator_demo.py — mobile manipulator demo client.

Sends a coupled base+arm pose goal to arche_node that requires base translation
and arm reach: target is +3 m forward, +0.6 m up, oriented +90° yaw in the
world frame.
"""

import math
import sys

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from arche_msgs.action import PlanWholeBody
from arche_msgs.msg import TaskGoal, WholeBodyState
from geometry_msgs.msg import PoseStamped


_ARM_JOINTS = [
    'fr3v2_joint1', 'fr3v2_joint2', 'fr3v2_joint3',
    'fr3v2_joint4', 'fr3v2_joint5', 'fr3v2_joint6', 'fr3v2_joint7',
]


def _start_state(node: Node) -> WholeBodyState:
    state = WholeBodyState()
    state.stamp = node.get_clock().now().to_msg()
    state.joint_names = list(_ARM_JOINTS)
    # Pinocchio planar-SE2 layout: [x, y, cos(theta), sin(theta), arm...]
    state.q = [0.0, 0.0, 1.0, 0.0,
               0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785]
    state.v = [0.0] * (3 + len(_ARM_JOINTS))
    state.world_revision = 0
    state.base_type = WholeBodyState.BASE_PLANAR_SE2
    return state


def _pose_goal() -> TaskGoal:
    """Goal at +3 m forward, +0.6 m up, +90° yaw — needs base motion + arm."""
    goal = TaskGoal()
    goal.type = TaskGoal.POSE
    pose = PoseStamped()
    pose.header.frame_id = 'world'
    pose.pose.position.x = 3.0
    pose.pose.position.y = 0.0
    pose.pose.position.z = 0.6
    half = math.pi / 4.0  # +90° around Z → quaternion (0, 0, sin, cos).
    pose.pose.orientation.x = 0.0
    pose.pose.orientation.y = 0.0
    pose.pose.orientation.z = math.sin(half)
    pose.pose.orientation.w = math.cos(half)
    goal.pose = pose
    goal.tip_frame = 'fr3v2_link8'
    return goal


class MobileManipulatorDemo(Node):

    def __init__(self) -> None:
        super().__init__('mobile_manipulator_demo')
        self._client = ActionClient(self, PlanWholeBody, 'plan_whole_body')

    def run(self) -> int:
        self.get_logger().info("Waiting for 'plan_whole_body' action server...")
        if not self._client.wait_for_server(timeout_sec=15.0):
            self.get_logger().error('Action server not available')
            return 1

        goal_msg = PlanWholeBody.Goal()
        goal_msg.start = _start_state(self)
        goal_msg.goals = [_pose_goal()]
        goal_msg.planner_id = 'ompl/RRTConnect'
        goal_msg.time_budget.sec = 15

        self.get_logger().info(
            'Sending coupled base+arm PlanWholeBody goal '
            '(+3 m forward, +0.6 m up, +90° yaw)...')
        send_future = self._client.send_goal_async(
            goal_msg,
            feedback_callback=lambda fb: self.get_logger().info(
                f'  progress={fb.feedback.progress:.2f} '
                f'phase={fb.feedback.current_phase}'))
        rclpy.spin_until_future_complete(self, send_future)

        gh = send_future.result()
        if gh is None or not gh.accepted:
            self.get_logger().error('Goal rejected')
            return 2

        self.get_logger().info('Goal accepted, waiting for result...')
        result_future = gh.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        wrapped = result_future.result()
        if wrapped is None:
            self.get_logger().error('No result returned')
            return 3

        result = wrapped.result
        n_pts = len(result.trajectory.points)
        base_t = result.trajectory.base_type
        self.get_logger().info(
            f'success={result.success} status_code={result.status.code} '
            f"message='{result.status.message}' "
            f'trajectory_points={n_pts} base_type={base_t}')
        if result.success and n_pts >= 2:
            first_q = list(result.trajectory.points[0].q)
            last_q = list(result.trajectory.points[-1].q)
            if len(last_q) >= 4:
                dx = last_q[0] - first_q[0]
                dy = last_q[1] - first_q[1]
                dyaw = math.atan2(last_q[3], last_q[2]) - \
                    math.atan2(first_q[3], first_q[2])
                self.get_logger().info(
                    f'base delta: dx={dx:+.2f} m dy={dy:+.2f} m '
                    f'dyaw={math.degrees(dyaw):+.1f}°')
        return 0 if result.success else 4


def main() -> int:
    rclpy.init()
    demo = MobileManipulatorDemo()
    try:
        rc = demo.run()
    finally:
        demo.destroy_node()
        rclpy.shutdown()
    return rc


if __name__ == '__main__':
    sys.exit(main())
