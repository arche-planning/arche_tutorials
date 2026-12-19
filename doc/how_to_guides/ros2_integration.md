# ROS 2 integration

`arche_ros2` and `arche_bringup` integrate Arche into ROS 2 Lyrical using a lifecycle node (`arche_node`) and a `ros2_control` controller (`arche_controller`).

## Launch a robot

Use `arche_bringup/launch/arche.launch.py`:

```bash
source install/setup.bash
ros2 launch arche_bringup arche.launch.py robot:=fr3 use_mock_hardware:=true rviz:=true
```

Supported `robot:=` values:

- `fr3`: Franka Research 3 (`fr3v2`), fixed base, 7-DoF arm, sphere barriers enabled.
- `mobile_manipulator`: Neobotix MPO-700 + FR3v2, `planar_se2` base. `arche.launch.py` passes `fixed_wheels:=true` to the MPO-700 xacro, so base motion is plan-only unless an external base simulator provides `/odom` and consumes `cmd_vel`.
- `humanoid`: Unitree G1, pinned fixed base, 29 actuated joints, `left_arm` group.

## Run the example clients

```bash
ros2 run arche_examples arm_only_demo
ros2 run arche_examples mobile_manipulator_demo
```

## Action and topic reference

For the full list of `arche_node` actions, topics, and parameters (including `PlanWholeBody`, `ComputeIK`, `CheckCollision`, `ExecuteTrajectory`, `TrackCartesian`, `AttachObject`, and `FollowBasePath`), see [ROS 2 API](https://github.com/ipa-vsp/arche/blob/main/docs/api/ros2.md).
