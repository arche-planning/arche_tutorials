# Arche tutorials

Examples and user guides for [Arche](https://github.com/ipa-vsp/arche). The API reference, architecture and research reports stay in the arche repository.

Arche plans robot motion and tracks it against measured joint positions.
You can use the C++20 library or its Python bindings without ROS.
With ROS 2, you can inspect a plan before you ask the controller to move.

## Try a plan without motion

Follow the [installation guide](doc/getting_started/installation.md) first.
Start each terminal at the workspace root with your ROS distribution active.
In the first terminal, start the mock Franka FR3:

```bash
source install/setup.bash
ros2 launch arche_bringup arche.launch.py robot:=fr3 use_mock_hardware:=true
```

In the second terminal, check the node:

```bash
source install/setup.bash
ros2 lifecycle get /arche_node
ros2 control list_controllers
```

Wait for `active` on the node, `joint_state_broadcaster` and `arche_controller`.
Then request a plan:

```bash
ros2 run arche_examples arm_only_demo --plan-only
```

The client reports a trajectory. Without `--plan-only`, the client also requests execution.
If the node stays inactive, check the [startup sequence](https://github.com/ipa-vsp/arche/blob/main/docs/architecture/index.md#startup-and-motion).

## What the examples demonstrate

| `robot` | Mock hardware examples | Limits |
|---|---|---|
| `fr3` | Plan, execute, cancel and avoid a moving sphere | Only preset with robot spheres for the reactive controller |
| `mobile_manipulator` | Plan for the MPO-700 base and FR3 arm together | No base driving test. The mock does not supply base odometry. |
| `humanoid` | Track a path with the left hand of a Unitree G1 | Fixed pelvis. No balance control or walking. |

These examples do not establish safe operation on physical hardware.
The [research reports](https://github.com/ipa-vsp/arche/blob/main/docs/research/index.md) describe experiments, not guarantees for the controller.

## Find a guide

For a first Python example, start with [your first plan](doc/getting_started/first_plan.md).
For a different robot or planner, see the [ROS 2 settings](https://github.com/ipa-vsp/arche/blob/main/docs/api/ros2.md).
The [architecture diagrams](https://github.com/ipa-vsp/arche/blob/main/docs/architecture/index.md) show how a goal becomes a command.

```{toctree}
:maxdepth: 2

doc/getting_started/index
doc/tutorials/index
doc/how_to_guides/index
doc/concepts/index
```
