# Robot catalogue and multi-simulator demos

This tutorial uses the arche-planning repositories that `arche_tutorials.repos` imports:

| Repository | What it gives you |
|---|---|
| `arche_cells` | Cells with standard mount frames: `table_cell`, `shelf_cell`, `bin_cell`, `cage_cell` and the IPA 326 `kiwi_cell`, `techtory_cell`, `ur5e_cell` |
| `arche_robot_descriptions` | `robots.yaml` catalogue of 20 robots: arms, mobile bases (MPO-700, MPO-500, ROX, Ridgeback, RB-Kairos) and humanoids (Unitree G1, H1, AgiBot G2) |
| `arche_scenes` | A composer that turns `scene.yaml` (cell + robots) into URDF, SRDF, sphere and XRDF files; 45 presets are generated at build time |
| `arche_bench_scenes` | Benchmark scenes (table, shelf, bin, cage, narrow passage) with start/goal queries for arm, mobile manipulator and humanoid classes |
| `arche_simulation` | Package `arche_sim`: run an Arche plan in Gazebo, MuJoCo, MuJoCo Warp, Newton or Isaac Sim |

## Build

From the workspace root:

```bash
source /opt/ros/lyrical/setup.bash
colcon build --symlink-install --packages-up-to arche_sim arche_scenes arche_bench_scenes --parallel-workers 4
source install/setup.bash
```

## Look at a scene

Every preset name is `<combination>__<cell>`, for example `single_arm__table_cell`, `dual_arm__table_cell`,
`mobile_dual_arm__table_cell` or `humanoid__table_cell`. The generated files are in
`install/arche_scenes/share/arche_scenes/generated/<preset>/`.

```bash
ros2 launch arche_scenes display.launch.py scene:=dual_arm__table_cell
```

An unknown scene name stops the launch with the list of installed presets.

## Python environment for the simulators

`arche_sim` needs MuJoCo and, for the GPU backends, Warp and Newton. Use one venv that also sees the ROS packages:

```bash
uv venv --system-site-packages --python /usr/bin/python3 .venv
source .venv/bin/activate
uv pip install "mujoco~=4.1.0" "mujoco-core~=4.1.0" trimesh pycollada pytest
uv pip install warp-lang==1.20.1 "mujoco-warp~=4.1.0" newton==1.9.0   # GPU backends, needs CUDA
```

Keep the `~=4.1.0` pins: MuJoCo 4.2 breaks Newton 1.9. For MuJoCo through ros2_control install
`ros-lyrical-mujoco-ros2-control`.

## Run a demo without ROS

The demo plans with Arche (`ompl/RRTConnect`), plays the plan back in the simulator and prints one JSON line with
`success`, `plan_s`, `max_track_err` and `final_err` (radians):

```bash
python -m arche_sim.demo --preset single_arm__table_cell --backend mujoco
python -m arche_sim.demo --preset humanoid__table_cell --backend newton
```

Backends without ROS: `mujoco` (CPU), `mujoco_warp`, `newton`, `isaac`. The first GPU run compiles kernels (25 to 90 s).

## Run a demo in Gazebo or MuJoCo through ros2_control

Start the simulator in one terminal and run the demo against it in another, with the same output directory:

```bash
ros2 launch arche_sim sim.launch.py preset:=dual_arm__table_cell backend:=gazebo headless:=true out:=/tmp/arche_sim/dual
python -m arche_sim.demo --preset dual_arm__table_cell --backend gazebo --out /tmp/arche_sim/dual
```

Use `backend:=mujoco` with `--backend mujoco_ros` for MuJoCo through ros2_control. The demo first drives the robot to
the plan start, then sends the plan to `/arche_jtc/follow_joint_trajectory` and records `/joint_states`.

## Measured results

Measured on 2026-12-19 in WSL Ubuntu 26.04 with ROS 2 Lyrical and an RTX 3080. Values are `plan_s` /
`max_track_err` / `final_err`. CPU MuJoCo, MuJoCo Warp and Newton gave the same values:

| Preset | mujoco, mujoco_warp, newton |
|---|---|
| `single_arm__table_cell` | 0.21 s / 0.043 / 0.026 |
| `dual_arm__table_cell` | 0.36 s / 0.030 / 0.010 |
| `mobile_dual_arm__table_cell` | 0.33 s / 0.026 / 0.011 |
| `humanoid__table_cell` | 0.77 s / 0.012 / 0.002 |

All four presets also succeed in Gazebo and in MuJoCo through ros2_control (`arche_sim` tests).

## Limits

- Arche cannot plan a URDF planar or floating root joint. The mobile base stays at a fixed pose and the humanoid moves
  only its arms, with the pelvis welded to the world.
- Isaac Sim needs Python 3.12. The `isaac` backend is written but has not been run.
- Gazebo sometimes reports the first goal as done without moving. The demo waits for an active controller and retries.
  If a run times out, run it again.
