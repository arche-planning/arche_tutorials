# Performance tuning

## Build in Release mode

Always benchmark and run real-time control with `-DCMAKE_BUILD_TYPE=Release`. Debug builds disable optimizations in Eigen, Pinocchio, coal, and ProxSuite.

## Use sphere models for reactive control

Exact mesh-to-mesh distance queries are expensive in a 200 Hz control loop. Use an SRDF sphere approximation (`load_sphere_model`, as in `arche_descriptions/srdf/fr3_spheres.srdf`) for fast barrier queries.

## Pre-allocate controller capacities

Set `body_capacity`, `pair_capacity`, and `row_capacity` in `BarrierParams` high enough for your worst-case scene so `arche::reactive::Controller` never allocates during a tick.

## Tune planner budgets and seeds

- Use `ompl/RRTConnect` + `trajopt/sco` for fast feasible + smooth paths.
- Use `collision_gradient="analytic"` (default) in `TrajOptPlanner`; reserve `"finite_difference"` for debugging or parity checks.
- Enable `-DARCHE_WITH_VAMP=ON` if you need SIMD-accelerated sampling on Panda arms.
