# Reactive controller

`arche::reactive::Controller` computes collision-aware joint velocity commands at real-time rates using ProxSuite.

## Key parameters

In `arche_bringup/config/*.yaml` (under `arche_controller.ros__parameters`):

- **Tracking gains and weights**: `cartesian_gain`, `cartesian_weight`, `joint_gain`, `joint_weight`, `posture_weight`, `damping`.
- **Kinematic limits**: `max_velocity`, `max_acceleration`, `max_dt`.
- **Control Barrier Functions (`barriers`)**: `margin` (clearance in m), `alpha` (barrier decay rate), `uncertainty`, `max_state_age`, `max_command_delay`, and pre-allocated capacities (`body_capacity`, `pair_capacity`, `row_capacity`).
- **Scene validity**: `scene_validity` (maximum age in seconds of dynamic-sphere updates before the controller fails closed).

In Python (`arche.ControllerParams`) and C++ (`arche::reactive::ControllerParams`), Cartesian tracking is configured via `primary = arche.CartesianTracking(tip, gain, weight, rows)`, joint limits via `max_velocity`, `velocity_limits`, `acceleration_limits`, and `max_dt`, and CBFs via `barriers = arche.BarrierParams()`.

## Zero-allocation real-time loop

All QP matrices and barrier buffers are pre-allocated during initialization based on `body_capacity`, `pair_capacity`, and `row_capacity`. Never resize the robot model or capacities inside the real-time tick. Run `ctest -R arche_alloc_test` (with `ARCHE_SANITIZE=OFF`) to verify zero heap allocations.
