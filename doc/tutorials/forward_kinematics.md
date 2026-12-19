# Forward kinematics

Compute frame poses and geometric Jacobians for a robot configuration using `arche.Kinematics`.

## Run the example

```bash
python3 src/arche_tutorials/examples/python/fk.py
```

```{literalinclude} ../../examples/python/fk.py
:language: python
```

Pass `arche.ReferenceFrame.WORLD`, `arche.ReferenceFrame.LOCAL`, or `arche.ReferenceFrame.LOCAL_WORLD_ALIGNED` to `kin.jacobian(...)` when you need a specific frame convention.
