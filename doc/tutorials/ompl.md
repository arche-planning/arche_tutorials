# Sampling-based planning with OMPL 2

Plan a collision-free joint-space path with `ompl/RRTConnect` and validate it against the same scene snapshot.

## Run the example

```bash
python3 src/arche_tutorials/examples/python/ompl.py
```

```{literalinclude} ../../examples/python/ompl.py
:language: python
```

Because `arche_core` uses `SplitMix64` seeded from `request.seed` and compiles with `-ffp-contract=off`, repeating the call with the same seed reproduces the same sampling sequence.
