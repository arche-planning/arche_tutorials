# Cartesian TCP planning

Plan a straight-line tool motion with SLERP orientation interpolation using `cartesian/linear` (alias `cartesian`).

## Run the example

```bash
python3 src/arche_tutorials/examples/python/cartesian.py
```

```{literalinclude} ../../examples/python/cartesian.py
:language: python
```

If any interpolated waypoint fails IK, exceeds `max_joint_step`, or collides with the scene, the planner reports the failure cleanly instead of jumping across configurations.
