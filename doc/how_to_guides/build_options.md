# Build options

`arche_core` provides CMake switches for optional backends, sanitizers, and tests. Pass them via `-D<OPTION>=ON` in standalone `cmake` or via `--cmake-args` in workspace-root `colcon build`.

## CMake switches (`arche_core/CMakeLists.txt`)

| Option | Default | Effect |
|---|---|---|
| `ARCHE_SANITIZE` | `OFF` | Enables AddressSanitizer and UndefinedBehaviorSanitizer (`-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer`) and sets `EIGEN_MALLOC_ALREADY_ALIGNED=1`. Disables `arche_alloc_test`. |
| `ARCHE_WITH_RUCKIG` | `OFF` | Links `ruckig::ruckig` into `arche_trajectory` and defines `ARCHE_WITH_RUCKIG`. |
| `ARCHE_WITH_OSQP` | `OFF` | Links `osqp::osqp` (OSQP 1.x) into `arche_planning` and defines `ARCHE_WITH_OSQP` so `TrajOptPlanner` accepts `qp_backend="osqp"`. |
| `ARCHE_WITH_VAMP` | `OFF` | Builds optional SIMD Panda planners (`vamp/RRTConnect`, `vamp/FCIT`) with pinned upstream VAMP and defines `ARCHE_WITH_VAMP`. |
| `BUILD_TESTING` | `ON` | Builds GoogleTest suites (`arche_smoke_test`, per-module `arche_<module>_test`, `arche_alloc_test`) and `arche_benchmarks` when Google Benchmark is found. |

## Examples

Workspace-root `colcon` build with Ruckig and OSQP:

```bash
colcon build --cmake-args \
  -DCMAKE_BUILD_TYPE=Release \
  -DARCHE_WITH_RUCKIG=ON \
  -DARCHE_WITH_OSQP=ON
```

Standalone `arche_core` build with VAMP (separate from `colcon`'s `build/` directory):

```bash
cmake -S src/arche/arche_core -B build-core -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DARCHE_WITH_VAMP=ON
cmake --build build-core
```

## Compiler flags

`arche_core` builds as C++20 (`CMAKE_CXX_STANDARD 20`, extensions off) with `-Wall -Wextra -Wpedantic -ffp-contract=off`. Disabling FMA contraction keeps seeded OMPL sampling deterministic across builds.
