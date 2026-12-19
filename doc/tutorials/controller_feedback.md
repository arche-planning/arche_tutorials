# Reactive controller feedback

Track a Cartesian target in closed loop by integrating the joint velocity commands from `arche.CartesianTracker` (which wraps `arche.Controller` and `arche.TrackingMonitor`).

## Run the example

```bash
python3 src/arche_tutorials/examples/python/tracking.py
```

```{literalinclude} ../../examples/python/tracking.py
:language: python
```

In ROS 2, `arche_controller` runs this same QP loop inside `ros2_control` with zero heap allocations per tick.
