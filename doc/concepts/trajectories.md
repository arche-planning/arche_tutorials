# Trajectories

Arche distinguishes between a geometric **`Path`** (a sequence of configurations `q`) and a timed **`Trajectory`** (samples with time `t`, position `q`, velocity `v`, and acceleration `a`).

## Path operations

- `path_length(model, path)`: Total configuration-space length using Pinocchio's manifold distance.
- `interpolate_count(model, path, count)`: Resamples a path to a fixed number of waypoints.
- `interpolate_by_resolution(model, path, resolution)`: Inserts waypoints so no step exceeds `resolution`.

## Time parameterization

Arche provides three built-in time-parameterization methods:

1. **`time_toppra`** (recommended): Time-Optimal Path Parameterization based on Reachability Analysis (TOPP-RA). Respects per-joint velocity and acceleration limits, plus optional `Payload` and `EffortConstraints` via `ToppraOptions`.
2. **`time_trapezoidal`**: Fast trapezoidal velocity profile with per-joint velocity and acceleration limits and optional `sample_period`.
3. **`time_legacy`**: Constant-speed timing bounded by `max_joint_velocity`.

When built with `-DARCHE_WITH_RUCKIG=ON`, `arche::trajectory` also includes the Ruckig jerk-limited online trajectory generator (`arche/trajectory/ruckig.hpp`).

## Validation

Use `validate_trajectory(model, trajectory, options, snapshot, stop)` to verify a trajectory before execution. It returns a list of `Violation` objects with `ViolationKind` values covering joint position, velocity, acceleration, effort, monotonic time, Cartesian position and orientation bounds (`CartesianConstraint`), and collision checks.
