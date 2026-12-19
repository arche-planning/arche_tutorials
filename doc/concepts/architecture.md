# Architecture overview

Arche is a layered C++20 framework. Each library in `arche_core` depends only on lower layers, which keeps the core testable and free of ROS 2 dependencies.

![Arche 2 high-level system architecture](overview.png)

## C++20 core layers (`arche_core`)

From bottom to top, `arche_core` defines ten static modules:

1. **`arche::core`**: Error codes (`ErrorCode`, `Error`), typed parameter maps (`Params`), deterministic PRNG (`SplitMix64`), and base types (`BaseType`).
2. **`arche::model`**: Robot model loading from URDF and SRDF via Pinocchio 4, joint groups, mimic joints, and limit tightening.
3. **`arche::kinematics`**: Forward kinematics, frame Jacobians, and center-of-mass (CoM) calculations.
4. **`arche::scene`**: Immutable scene snapshots (`SceneSnapshot`), primitive shapes, meshes, dynamic spheres, voxel grids, and signed distance fields (`DistanceField`) backed by `coal`.
5. **`arche::collision`**: Exact and sphere-approximated collision checking (`CollisionChecker`, `loadSphereModel`), contact reports, and pair distances.
6. **`arche::ik`**: Closed-loop inverse kinematics (`Clik`) and QP-based whole-body inverse kinematics (`WholeBodyIk`) with pose, posture, CoM, and support-polygon tasks solved via ProxSuite.
7. **`arche::trajectory`**: Geometric paths (`Path`), timed trajectories (`Trajectory`), interpolation, TOPP-RA and trapezoidal time parameterization, optional Ruckig backend, JSON I/O, and trajectory validation.
8. **`arche::planning`**: `MotionPlanner` interface, `PlannerRegistry`, OMPL 2 sampling planners, linear Cartesian planner, TrajOpt sequential convex optimization (SCO), optional VAMP planners, and `PlanningPipeline`.
9. **`arche::reactive`**: Real-time QP velocity controller (`Controller`) with control barrier functions (CBFs), MPC helpers, and `RecedingHorizon` replanning.
10. **`arche::execution`**: Reference sampling, `CartesianTracker`, `TrackingMonitor`, `DeviationLog`, `ReplanningSupervisor`, and `MeasuredStopDetector`.

## Adapters and applications

- **`arche_python`**: Exposes `arche_core` to Python 3.10+ using `nanobind` and float64 NumPy arrays. Includes `arche.viser`, `arche.studio`, `arche.benchmark`, `arche.profile`, and `arche.research`.
- **`arche_ros2` & `arche_msgs`**: Wraps `arche_core` in a ROS 2 lifecycle node (`arche_node`) and a `ros2_control` controller (`arche_controller`).
- **`arche_bringup` & `arche_descriptions`**: Provides URDF/SRDF/XRDF assets, sphere models, and launch files for FR3, MPO-700 + FR3, and pinned Unitree G1.

For detailed C++20 module diagrams and design decisions, see [Arche 2 architecture](https://github.com/ipa-vsp/arche/blob/main/docs/architecture/index.md).
