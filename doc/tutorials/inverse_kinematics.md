# Inverse kinematics

Solve for a joint configuration that places a tool frame at a target `SE(3)` pose using `arche.Clik` or `arche.WholeBodyIk`.

## Run the example

```bash
python3 src/arche_tutorials/examples/python/ik.py
```

```{literalinclude} ../../examples/python/ik.py
:language: python
```

For multi-task problems (for example, end-effector pose, posture regularization, and center-of-mass stability), use `WholeBodyIk` with `PoseTask`, `PostureTask`, `ComTask`, and `SupportPolygon`.
