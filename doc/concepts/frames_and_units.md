# Frames, units, and conventions

Arche follows standard SI units and Pinocchio 4 conventions throughout C++, Python, and ROS 2.

## Units

- **Length**: meters (m)
- **Angles**: radians (rad)
- **Time**: seconds (s)
- **Linear velocity / acceleration**: m/s, m/s²
- **Angular velocity / acceleration**: rad/s, rad/s²
- **Mass / force / torque**: kg, N, N·m

## Configuration and tangent vectors

- Configurations `q` have dimension `model.nq` and use `float64`.
- Velocities `v` and accelerations `a` live in the tangent space with dimension `model.nv` and use `float64`.
- For fixed-base revolute/prismatic arms, `nq == nv`.
- For planar SE(2) mobile bases (`BaseType::PlanarSE2`), the root joint uses `(x, y, cos(yaw), sin(yaw))` in `q` (4 elements) and `(vx, vy, wz)` in `v` (3 elements). Use `planar_configuration(x, y, yaw)` in Python to build planar base states.
- For floating SE(3) bases (`BaseType::FloatingSE3`), the root joint uses `(x, y, z, qx, qy, qz, qw)` in `q` (7 elements) and 6D spatial velocity in `v` (6 elements).
- In `arche_python`, multi-sample arrays store each configuration or tangent vector as a column.

## Coordinate frames

- All poses in `Scene`, `PoseGoal`, `CartesianPlanner`, and `CartesianReference` use the model's world frame.
- Jacobian queries (`Kinematics::frameJacobian` / `Kinematics.jacobian`) accept a `ReferenceFrame` (`WORLD`, `LOCAL`, or `LOCAL_WORLD_ALIGNED`).
- Quaternions follow `(x, y, z, w)` order in ROS 2 and Pinocchio's Eigen coefficient order.
- In `arche_python`, poses are 4×4 `float64` homogeneous transforms (`SE(3)`), and standalone orientations (such as `CartesianConstraint.orientation`) are 4-element `(x, y, z, w)` quaternions, matching `_arche.pyi`.

## Determinism

`arche_core` compiles with `-ffp-contract=off` and uses `SplitMix64` seeded from `PlanningRequest.seed` so seeded OMPL sampling is repeatable across runs.
