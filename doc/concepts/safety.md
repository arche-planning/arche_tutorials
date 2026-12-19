# Safety

:::{admonition} Not validated on physical hardware
:class: warning

Arche is developed and tested in simulation and with mock hardware. **Nothing in Arche is validated on physical hardware.** Do not connect Arche to a physical robot without an independent hardware safety system, emergency stop, and thorough site-specific validation.
:::

## Safety boundaries in software

Arche includes several software-level safety mechanisms, but none of them replace hardware safety:

- **Collision checking**: `CollisionChecker` (using URDF collision meshes or sphere approximations loaded via `loadSphereModel` / `load_sphere_model`) checks static scene geometry, dynamic spheres, and self-collision pairs (excluding SRDF disabled pairs).
- **Control Barrier Functions (CBFs)**: `Controller` enforces linear velocity inequalities with configurable `margin`, `alpha`, `uncertainty`, `max_state_age`, and `max_command_delay`.
- **Scene validity timeout**: `arche_controller` monitors `scene_validity` (default 0.1 s in bringup) and reacts if scene snapshots go stale.
- **Tracking limits**: `TrackingMonitor` triggers a fault if position error, orientation error, or QP failures persist longer than `breach_duration_s` or `qp_failure_duration_s` (`limits.breach_duration` and `limits.qp_failure_duration` in ROS 2 YAML).
- **Explicit hardware opt-in**: `arche_bringup/launch/arche.launch.py` defaults to `use_mock_hardware:=true` and requires an explicit, validated `robot_ip` when `use_mock_hardware:=false` on Franka robots.

## Before any hardware test

1. Verify joint limits, velocity limits, and acceleration limits in your URDF and controller YAML.
2. Keep a physical emergency stop within reach at all times.
3. Test the exact launch file and trajectory in mock mode and MuJoCo first.
4. Start with reduced velocity and acceleration caps.
