# Collision checking

Build a collision scene, take an immutable `SceneSnapshot`, and check robot configurations with `arche.CollisionChecker`.

## Run the example

```bash
python3 src/arche_tutorials/examples/python/collision.py
```

```{literalinclude} ../../examples/python/collision.py
:language: python
```

You can inspect contacts with `check(q)` (which returns a `ContactReport`) or query the closest pair with `min_distance(q)` (which returns a `PairDistance`), and load sphere approximations from SRDF using `arche.load_sphere_model(model, srdf_xml)`.
