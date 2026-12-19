# Cartesian tracking and replanning

Use `CartesianTracker`, `TrackingMonitor`, and `ReplanningSupervisor` to track Cartesian paths while monitoring error limits and dynamic obstacles.

## Tracking limits

Configure `arche_controller.limits` in ROS 2 YAML (or `TrackingLimits` in C++/Python):

- `position` / `position_m`: maximum allowed position error (m), default `0.05` in bringup
- `orientation` / `orientation_rad`: maximum allowed orientation error (rad), default `0.2` in bringup
- `breach_duration` / `breach_duration_s`: time (s) an error may exceed limits before faulting, default `0.5`
- `qp_failure_duration` / `qp_failure_duration_s`: time (s) consecutive QP failures may persist before faulting, default `0.25`

## Receding horizon

In `arche_bringup`, `arche_node` runs a receding-horizon TrajOpt loop (`horizon.enabled: true`, `rate_hz: 20.0`, `num_knots: 15`, `segment_dt: 0.1`, `safety_margin: 0.03`) to adapt the reference around moving obstacles.

## Closed-loop replanning supervision

`ReplanningSupervisor` consumes `ReplanningObservation` and `ReactiveTelemetry`, applies `ObstacleHysteresis`, and emits one of four actions: `ContinueAction`, `StopAction`, `PlanAction`, or `ResumeAction`. Pair it with `MeasuredStopDetector` to confirm the robot has stopped before switching plans.
