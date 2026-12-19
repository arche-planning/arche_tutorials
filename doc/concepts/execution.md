# Execution and reactive control

Arche pairs offline planning with a real-time reactive controller (`arche::reactive::Controller`) and an execution monitoring layer (`arche::execution`).

## Real-time reactive controller

`Controller` solves a small velocity-level QP at each control tick using ProxSuite. It tracks either a `JointTarget` or a `CartesianTarget` while respecting:

- Joint position, velocity, and acceleration limits
- Posture regularization
- Control Barrier Functions (CBFs) for sphere-based obstacle avoidance (`BarrierParams`)
- Non-holonomic base constraints when configured

The real-time control tick performs **zero heap allocations** after initialization. This invariant is enforced by `arche_alloc_test` in CI.

## Receding horizon

`RecedingHorizon` runs a background TrajOpt loop (for example at 20 Hz in `arche_bringup`) that continuously refines a short horizon of knots (`num_knots`, `segment_dt`, `safety_margin`) around moving obstacles and feeds updated references to the reactive controller.

## Tracking, monitoring, and replanning

- **`CartesianTracker`**: Combines `Controller`, `TrackingMonitor`, and `DeviationLog` to track per-tick target `SE(3)` poses (pair with `ReferenceSampler` to sample a `CartesianReference`).
- **`TrackingMonitor`**: Watches position error, orientation error, breach duration, and QP failure duration against `TrackingLimits`.
- **`ReplanningSupervisor`**: Decides when to `ContinueAction`, `StopAction`, `PlanAction`, or `ResumeAction` based on obstacle hysteresis and tracking telemetry.
- **`MeasuredStopDetector`**: Confirms that measured joint velocities have settled below stop thresholds before resuming or handing over.

In ROS 2, `arche_controller` runs this real-time loop inside `ros2_control` (typically at 200 Hz) while `arche_node` handles planning, scene updates, and action servers.
