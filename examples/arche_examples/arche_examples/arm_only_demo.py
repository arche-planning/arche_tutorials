# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Arche Maintainers
"""
arche_examples/arm_only_demo.py — FR3 plan-and-execute demo client.

Sends a PlanWholeBody goal to arche_node, then forwards the resulting
WholeBodyTrajectory to arche_node via the 'execute_trajectory' action
(tracked by arche_controller). Pass --plan-only to skip execution.
"""

import math
import sys

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from arche_msgs.action import ExecuteTrajectory, PlanWholeBody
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
    state.q = [0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785]
    state.v = [0.0] * len(_ARM_JOINTS)
    state.world_revision = 0
    state.base_type = WholeBodyState.BASE_FIXED
    return state


def _pose_goal() -> TaskGoal:
    goal = TaskGoal()
    goal.type = TaskGoal.POSE
    pose = PoseStamped()
    # Reachable standalone FR3 pose in world_frame ('world'), flange pointing down.
    pose.header.frame_id = 'world'
    pose.pose.position.x = 0.45
    pose.pose.position.y = 0.10
    pose.pose.position.z = 0.45
    pose.pose.orientation.x = math.cos(math.pi / 8.0)
    pose.pose.orientation.y = -math.sin(math.pi / 8.0)
    pose.pose.orientation.z = 0.0
    pose.pose.orientation.w = 0.0
    goal.pose = pose
    goal.tip_frame = 'fr3v2_link8'
    return goal


class ArmOnlyDemo(Node):

    def __init__(self, execute: bool = True) -> None:
        super().__init__('arm_only_demo')
        self._client = ActionClient(self, PlanWholeBody, 'plan_whole_body')
        self._exec_client = ActionClient(self, ExecuteTrajectory, 'execute_trajectory')
        self._execute = execute

    def run(self) -> int:
        self.get_logger().info("Waiting for 'plan_whole_body' action server...")
        if not self._client.wait_for_server(timeout_sec=15.0):
            self.get_logger().error("Action server not available")
            return 1

        goal_msg = PlanWholeBody.Goal()
        goal_msg.start = _start_state(self)
        goal_msg.goals = [_pose_goal()]
        goal_msg.planner_id = 'ompl/RRTConnect'
        goal_msg.time_budget.sec = 5

        self.get_logger().info("Sending PlanWholeBody goal...")
        send_future = self._client.send_goal_async(
            goal_msg,
            feedback_callback=lambda fb: self.get_logger().info(
                f"  progress={fb.feedback.progress:.2f} phase={fb.feedback.current_phase}"))
        rclpy.spin_until_future_complete(self, send_future)

        gh = send_future.result()
        if gh is None or not gh.accepted:
            self.get_logger().error("Goal rejected")
            return 2

        self.get_logger().info("Goal accepted, waiting for result...")
        result_future = gh.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        wrapped = result_future.result()
        if wrapped is None:
            self.get_logger().error("No result returned")
            return 3

        result = wrapped.result
        self.get_logger().info(
            f"success={result.success} status_code={result.status.code} "
            f"message='{result.status.message}' "
            f"trajectory_points={len(result.trajectory.points)}")
        if not result.success:
            return 4
        if not self._execute:
            return 0
        return self._run_execution(result.trajectory)

    def _run_execution(self, trajectory) -> int:
        self.get_logger().info("Waiting for 'execute_trajectory' action server...")
        if not self._exec_client.wait_for_server(timeout_sec=15.0):
            self.get_logger().error("Executor action server not available")
            return 5

        goal_msg = ExecuteTrajectory.Goal()
        goal_msg.trajectory = trajectory

        self.get_logger().info(
            f"Sending ExecuteTrajectory goal ({len(trajectory.points)} points)...")
        send_future = self._exec_client.send_goal_async(
            goal_msg,
            feedback_callback=lambda fb: self.get_logger().info(
                f"  executing... fraction_complete={fb.feedback.fraction_complete:.2f}"))
        rclpy.spin_until_future_complete(self, send_future)

        gh = send_future.result()
        if gh is None or not gh.accepted:
            self.get_logger().error("Execution goal rejected")
            return 6

        self.get_logger().info("Execution accepted, waiting for the arm to move...")
        result_future = gh.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        wrapped = result_future.result()
        if wrapped is None:
            self.get_logger().error("No execution result returned")
            return 7

        result = wrapped.result
        self.get_logger().info(
            f"execution success={result.success} message='{result.message}'")
        return 0 if result.success else 8


def main() -> int:
    rclpy.init()
    demo = ArmOnlyDemo(execute='--plan-only' not in sys.argv)
    try:
        rc = demo.run()
    finally:
        demo.destroy_node()
        rclpy.shutdown()
    return rc


if __name__ == '__main__':
    sys.exit(main())
