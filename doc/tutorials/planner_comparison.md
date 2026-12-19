# Comparing planners

Arche registers multiple planners behind the same `MotionPlanner` interface so you can compare them on identical `PlanningRequest` and `SceneSnapshot` inputs.

## Available planner IDs

Query registered planners at runtime:

```python
import arche
print(arche.planner_ids())
```

Typical built-in IDs are:

- `ompl/RRTConnect`: fast bidirectional sampling planner
- `ompl/RRTstar`, `ompl/BITstar`, `ompl/AITstar`: asymptotically optimal sampling planners
- `trajopt/sco`: sequential convex optimization (smooths a linear or OMPL seed)
- `cartesian/linear` (alias `cartesian`): straight-line TCP motion for a single `PoseGoal`
- `vamp/RRTConnect`, `vamp/FCIT`: optional SIMD Panda planners when built with `-DARCHE_WITH_VAMP=ON`

## Pipeline combination

Use `arche.PlanningPipeline(optimizer=arche.TrajOptPlanner(...))` to smooth paths produced by a sampling planner (such as `ompl/RRTConnect`) before timing and validation. In `arche_bringup/config/*.yaml`, `planning.planners: ["ompl/RRTConnect", "trajopt/sco"]` registers both planners on `arche_node` so callers can select either by `planner_id` (defaulting to the first entry).

For systematic multi-seed comparisons, use `arche-benchmark` with the YAML suites in `examples/benchmark/` of the arche repository. See [Benchmarks](../how_to_guides/benchmarks.md).
