# Planning

Planning in Arche separates **geometric path finding** from **time parameterization**. A `MotionPlanner` takes a `PlanningRequest` and an immutable `SceneSnapshot`, and returns a `PlanResult` containing a collision-free geometric `Path`.

## Built-in planners

Every planner is created by ID through `PlannerRegistry` (or `arche.create_planner(id, params)` in Python):

| Planner ID | Backend | Goal types | Notes |
|---|---|---|---|
| `ompl/RRTConnect` | OMPL 2 | `JointGoal`, `PoseGoal` | Fast bidirectional sampling planner (default in bringup) |
| `ompl/RRTstar` | OMPL 2 | `JointGoal`, `PoseGoal` | Asymptotically optimal sampling planner |
| `ompl/BITstar` | OMPL 2 | `JointGoal`, `PoseGoal` | Batch Informed Trees |
| `ompl/AITstar` | OMPL 2 | `JointGoal`, `PoseGoal` | Adaptively Informed Trees |
| `cartesian/linear` (alias `cartesian`) | `CartesianPlanner` | Single `PoseGoal` | Straight-line translation + SLERP rotation with IK and collision checks |
| `trajopt/sco` | `TrajOptPlanner` | `JointGoal` | Sequential convex optimization (SCO) with sparse ProxQP (or optional OSQP) |
| `vamp/RRTConnect`, `vamp/FCIT` | VAMP (optional) | `JointGoal` | Available only when built with `-DARCHE_WITH_VAMP=ON` (Panda) |

## Planner settings and defaults

### OMPL planners (`ompl/*`)

| Parameter | Default | Description |
|---|---|---|
| `compound_state_weights.se2` | `1.0` | Distance weight for planar SE(2) base motion |
| `compound_state_weights.arm` | `0.5` | Distance weight for arm joints in compound spaces |
| `simplify_time` | `1.0` | Time budget (s) for seeded path simplification |
| `interpolation_resolution` | `0.05` | Resolution for path interpolation |
| `num_ik_seeds` | `10` | IK seeds sampled when solving `PoseGoal` (range `[1, 100]`) |

### Linear Cartesian planner (`cartesian/linear`, `cartesian`)

| Parameter | Default | Description |
|---|---|---|
| `position_step` | `0.01` | Maximum translation step per waypoint (m) |
| `rotation_step` | `0.05` | Maximum rotation step per waypoint (rad) |
| `max_joint_step` | `0.3` | Maximum allowed joint jump between consecutive waypoints (rad) |

### TrajOpt planner (`trajopt/sco`)

| Parameter | Default | Description |
|---|---|---|
| `num_waypoints` | `50` | Number of trajectory knots (minimum 3) |
| `safety_margin` | `0.01` | Collision clearance margin (m) |
| `smoothness_weight` | `1.0` | Weight on joint-space smoothness |
| `collision_weight` | `50.0` | Weight on collision penalty |
| `max_iterations` | `20` | Maximum SCO outer iterations |
| `trust_initial` | `0.1` | Initial trust-region radius |
| `tol` | `1e-4` | Convergence tolerance |
| `max_joint_velocity` | `1.0` | Joint velocity bound used in SCO |
| `segment_dt` | `0.1` | Nominal segment duration (s) |
| `fd_step` | `1e-3` | Finite-difference step when `collision_gradient="finite_difference"` |
| `collision_gradient` | `"analytic"` | `"analytic"` or `"finite_difference"` |
| `qp_backend` | `"proxqp"` | `"proxqp"` or `"osqp"` (requires `ARCHE_WITH_OSQP=ON`) |

## Planning pipeline

`PlanningPipeline` runs a `MotionPlanner`, applies an optional trajectory optimizer (such as `TrajOptPlanner`), then time-parameterizes and validates the resulting trajectory.

## Cancellation and budgets

Every planner respects `PlanningRequest.time_budget` and `std::stop_token` (`StopSource` in Python) so long-running plans can be canceled cleanly.
