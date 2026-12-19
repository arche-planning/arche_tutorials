# Launch files

Every launch file and executable used in these guides, with its arguments. Run `ros2 launch <package> <file> --show-args` to print the same list from your installation.

## Overview

| Command | Repository | Starts |
| ------- | ---------- | ------ |
| `ros2 launch arche_bringup arche.launch.py` | [arche](https://github.com/ipa-vsp/arche) | Arche for FR3, the MPO-700 + FR3 mobile manipulator or Unitree G1: robot_state_publisher, ros2_control, `arche_controller`, `arche_node`, optional RViz |
| `ros2 launch arche_descriptions display.launch.py` | [arche](https://github.com/ipa-vsp/arche) | The sample robot descriptions in RViz with a joint state publisher |
| `ros2 launch arche_controller_sim fr3.launch.py` | this repository, `examples/arche_controller_sim` | FR3 in an isolated namespace on mock hardware or MuJoCo |
| `ros2 launch arche_controller_sim tracking.launch.py` | this repository, `examples/arche_controller_sim` | Whole-body tracking for FR3 or the pinned humanoid on mock hardware or MuJoCo |
| `ros2 launch arche_scenes display.launch.py` | [arche_scenes](https://github.com/arche-planning/arche_scenes) | A composed cell + robot scene preset in RViz |
| `ros2 launch arche_sim sim.launch.py` | [arche_simulation](https://github.com/arche-planning/arche_simulation) | A scene preset in a simulator backend (mock, Gazebo or MuJoCo) |
| `ros2 run arche_examples arm_only_demo` | this repository, `examples/arche_examples` | Sends one `PlanWholeBody` goal to a running FR3 bringup |
| `ros2 run arche_examples mobile_manipulator_demo` | this repository, `examples/arche_examples` | Sends a whole-body goal to a running mobile manipulator bringup |

## `arche_bringup arche.launch.py`

| Argument | Default | Values |
| -------- | ------- | ------ |
| `robot` | `fr3` | `fr3`, `mobile_manipulator`, `humanoid` |
| `use_mock_hardware` | `true` | `true`, `false` |
| `robot_ip` | empty | FR3 controller address, required for `fr3` and `mobile_manipulator` when `use_mock_hardware:=false` |
| `rviz` | `false` | `true` starts RViz |
| `params_file` | empty | Override YAML, defaults to `config/<robot>.yaml` |

```bash
ros2 launch arche_bringup arche.launch.py robot:=fr3 use_mock_hardware:=true rviz:=true
```

Guides: [Your first plan](../getting_started/first_plan.md), [ROS 2 integration](ros2_integration.md).

## `arche_descriptions display.launch.py`

| Argument | Default | Values |
| -------- | ------- | ------ |
| `robot` | `mobile_manipulator` | `mobile_manipulator`, `humanoid` |
| `gui` | `true` | `true` uses `joint_state_publisher_gui`, `false` the headless publisher |

```bash
ros2 launch arche_descriptions display.launch.py robot:=humanoid
```

## `arche_controller_sim fr3.launch.py`

| Argument | Default | Values |
| -------- | ------- | ------ |
| `backend` | `mock` | `mock`, `mujoco` |
| `headless` | `true` | `true`, `false` (MuJoCo viewer) |
| `namespace` | `arche_sim` | Any non-empty namespace |

```bash
ros2 launch arche_controller_sim fr3.launch.py backend:=mujoco headless:=false
```

## `arche_controller_sim tracking.launch.py`

| Argument | Default | Values |
| -------- | ------- | ------ |
| `robot` | `fr3` | `fr3`, `humanoid` |
| `backend` | `mock` | `mock`, `mujoco` |
| `headless` | `true` | `true`, `false` |
| `namespace` | `arche_sim` | Any non-empty namespace |

```bash
ros2 launch arche_controller_sim tracking.launch.py robot:=humanoid backend:=mock
```

Guides: [Simulation](simulation.md), [Tracking](tracking.md).

## `arche_scenes display.launch.py`

| Argument | Default | Values |
| -------- | ------- | ------ |
| `scene` | required | A preset name such as `dual_arm__table_cell` |
| `gui` | `true` | `true` uses `joint_state_publisher_gui`, `false` the headless publisher |

```bash
ros2 launch arche_scenes display.launch.py scene:=dual_arm__table_cell
```

## `arche_sim sim.launch.py`

| Argument | Default | Values |
| -------- | ------- | ------ |
| `preset` | required | A scene preset name from `arche_scenes` |
| `backend` | `mock` | `mock`, `gazebo`, `mujoco` (`mujoco_ros2_control`) |
| `headless` | `true` | `true`, `false` |
| `out` | empty | Cache directory for converted assets |

```bash
ros2 launch arche_sim sim.launch.py preset:=dual_arm__table_cell backend:=gazebo headless:=true out:=/tmp/arche_sim/dual
```

The launch file converts the preset with `python3 -m arche_sim.convert`, so start it with the Python environment that has MuJoCo installed (see the tutorial).

Guide: [Robot catalogue and multi-simulator demos](../tutorials/multi_simulator_demos.md).

## Known issues

Checked with ROS 2 Lyrical on 2026-12-19.

- `arche_controller_sim fr3.launch.py backend:=mujoco`: while the arm is idle, `fr3v2_joint2` drifts to its upper limit and the controller manager logs `Command of at least one joint is out of limits`. Planning still works, and the mock backend is not affected.
- `arche_bringup arche.launch.py robot:=mobile_manipulator` needs the `neo_mpo_700-2` and `franka_description` packages from the arche repository (`src/arche/assets`). If a workspace sourced after Arche also provides those package names, for example the upstream clones from `arche_robot_descriptions/arche_robots.repos`, the MPO-700 description loses its arm and the controller manager waits for a `ros2_control` tag forever.
- Stopping `robot:=humanoid` bringup or `tracking.launch.py backend:=mujoco` with Ctrl-C can end `ros2_control_node` with exit code -6. This happens only on shutdown.
- `gui:=false` still starts RViz in the display launch files, so they need a display.
