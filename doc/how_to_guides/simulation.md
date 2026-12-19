# Simulation

`examples/arche_controller_sim` provides isolated ROS 2 simulation launches for `fr3` and pinned `humanoid` using either `mock` hardware or `mujoco` (`mujoco_ros2_control`).

It runs the Arche controller (`arche_node` and `arche_controller`) in the loop. To load the arche-planning scene presets into Gazebo, MuJoCo, MuJoCo Warp or Newton, use the `arche_sim` package from the arche_simulation repository instead: see [Robot catalogue and multi-simulator demos](../tutorials/multi_simulator_demos.md).

## Mock simulation (no extra dependencies)

Run FR3 in an isolated `/arche_sim` namespace:

```bash
source install/setup.bash
ros2 launch arche_controller_sim fr3.launch.py backend:=mock
```

Run whole-body tracking simulation for FR3 or pinned humanoid:

```bash
ros2 launch arche_controller_sim tracking.launch.py robot:=fr3 backend:=mock
ros2 launch arche_controller_sim tracking.launch.py robot:=humanoid backend:=mock
```

## MuJoCo simulation

To use `backend:=mujoco`, import the simulation dependencies listed in `src/arche_tutorials/examples/arche_controller_sim/simulation.repos` into your workspace and rebuild with `colcon build`.

Then launch with `backend:=mujoco` (add `headless:=true` on servers without a display):

```bash
ros2 launch arche_controller_sim fr3.launch.py backend:=mujoco headless:=true
ros2 launch arche_controller_sim tracking.launch.py robot:=fr3 backend:=mujoco headless:=true
```

When `backend:=mujoco`, the launch file sets `use_sim_time:=true` and starts `mujoco_ros2_control/ros2_control_node`.

## Namespace isolation

Both launch files require a non-empty `namespace` (default `arche_sim`) and remap `/tf` and `/tf_static` into that namespace so simulation does not collide with other ROS 2 nodes on the same machine.
