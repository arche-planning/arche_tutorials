# Viser browser applications

`arche_python` ships four browser-based workspaces built on [Viser](https://viser.studio/) (installed via `pip install -e "src/arche/arche_python[viser]"`), exposed through `arche-viser`, `arche-studio`, and `arche-benchmark`.

## `arche-viser`

An interactive 3D URDF robot viewer in the browser (`demo` mode or live `ros` joint states via `arche.viser.stream`), with a coordinate-frames toggle. It also dispatches `arche-viser setup`, `arche-viser studio`, and `arche-viser benchmark`.

## `arche-viser setup`

A browser-based setup wizard (`arche.viser.setup`) for importing URDF/xacro models, checking collision pairs, and generating Arche robot profile configurations.

## `arche-studio`

TCP Studio (`arche.studio` and `arche.viser.studio`) is a browser workspace for authoring robot scenes, placing TCP waypoints, running IK and collision checks, and validating studio YAML files. Sample studio configurations live in `examples/studio/` of the arche repository.

## `arche-benchmark`

A CLI for running planner benchmark suites (`examples/benchmark/*.yaml` in the arche repository) and aggregating reports (`arche.benchmark`), plus a browser dashboard (`arche-benchmark dashboard` / `arche.viser.benchmark`) for comparing planners side by side.

See the [Viser viewer](../how_to_guides/viser_viewer.md), [TCP Studio](../how_to_guides/tcp_studio.md), [Setup wizard](../how_to_guides/setup_wizard.md), and [Benchmarks](../how_to_guides/benchmarks.md) how-to guides for usage details.
