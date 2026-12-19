# Mobile manipulation

Work with planar SE(2) mobile manipulators without treating base yaw as a linear scalar in `q`.

## Run the example

```bash
python3 src/arche_tutorials/examples/python/mobile.py
```

```{literalinclude} ../../examples/python/mobile.py
:language: python
```

## ROS 2 bringup note

In `arche_bringup`, `robot:=mobile_manipulator` configures the Neobotix MPO-700 + FR3v2 with `base_type: "planar_se2"`. Because `arche.launch.py` passes `fixed_wheels:=true` to the MPO-700 xacro and has no wheel simulator, base motion is plan-only unless an external base/odometry source is running. See [Workflows](../getting_started/workflows.md).
