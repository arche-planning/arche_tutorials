# Workflows

Arche supports three main ways to work: standalone Python scripts and browser apps, ROS 2 bringup with mock or simulated robots, and direct C++20 integration.

## Supported robot configurations

`arche_bringup/launch/arche.launch.py` provides three built-in robot profiles:

| `robot:=` value | Base type | Control scope | Notes |
|---|---|---|---|
| `fr3` | `fixed` | 7-DoF arm (`whole_body`). The mock launch switches to `position` commands (`fr3.yaml` sets `velocity` for hardware) | Uses sphere barriers from `arche_descriptions/srdf/fr3_spheres.srdf`. Mock hardware by default. |
| `mobile_manipulator` | `planar_se2` | MPO-700 omnidirectional base + FR3v2 arm | `arche.launch.py` passes `fixed_wheels:=true` to the MPO-700 xacro. There is no built-in wheel simulator, so base motion is plan-only unless an external base/odometry source is running. |
| `humanoid` | `fixed` (pinned) | Unitree G1, 29 actuated joints, `left_arm` group (`left_rubber_hand`) | Pinned fixed base. The default bringup configures no sphere barriers. |

Launch any profile with:

```bash
ros2 launch arche_bringup arche.launch.py robot:=fr3 use_mock_hardware:=true
ros2 launch arche_bringup arche.launch.py robot:=mobile_manipulator use_mock_hardware:=true
ros2 launch arche_bringup arche.launch.py robot:=humanoid use_mock_hardware:=true
```

Pass `rviz:=true` to open RViz with the robot's view configuration.

## Simulation workflows

`examples/arche_controller_sim` provides isolated simulation launches in a namespace (default `/arche_sim`) supporting `backend:=mock` and `backend:=mujoco`:

```bash
ros2 launch arche_controller_sim fr3.launch.py backend:=mock
ros2 launch arche_controller_sim tracking.launch.py robot:=fr3 backend:=mujoco headless:=true
```

See [Simulation](../how_to_guides/simulation.md) for MuJoCo setup and `simulation.repos`.

## Python and Viser workflows

- Offline planning and analysis: Use `import arche` with NumPy arrays for kinematics, IK, collision checking, OMPL, TrajOpt, TOPP-RA, and reactive control.
- Interactive viewer: Run `arche-viser` to inspect URDF models and live ROS joint states in a browser (and launch `setup`, `studio`, or `benchmark` subcommands).
- TCP Studio: Run `arche-studio` to author and validate waypoints and scenes.
- Benchmarks: Run `arche-benchmark` to compare planners across YAML benchmark suites in `examples/benchmark/` of the arche repository.
