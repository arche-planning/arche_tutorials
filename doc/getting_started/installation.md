# Installation

Arche = three parts: C++20 core lib (`arche_core`), Python package (`arche_python`), ROS 2 Lyrical packages.

## System requirements

- Linux (x86_64 or arm64). C++20 compiler (GCC 12+ or Clang 16+).
- CMake 3.22+, Ninja.
- Pinocchio 4, coal.
- ProxSuite (sparse + dense QP solver).
- OMPL 2 (`find_package(ompl 2 CONFIG REQUIRED)`).
- TinyXML-2, Expat, `nlohmann_json`.
- Python 3.10+ (for `arche_python`, Viser tools).
- ROS 2 Lyrical. Optional. Need it for `arche_ros2`, `arche_msgs`, `arche_bringup`, simulation.

Optional deps. Turn on at configure time:

- **Ruckig** (`-DARCHE_WITH_RUCKIG=ON`): jerk-limited online trajectory generation.
- **OSQP 1.x** (`-DARCHE_WITH_OSQP=ON`): OSQP backend for TrajOpt.
- **VAMP** (`-DARCHE_WITH_VAMP=ON`): SIMD-fast Panda sampling planners.
- **GoogleTest** (`-DBUILD_TESTING=ON`, default): unit + allocation tests.
- **Google Benchmark**: C++ microbenchmarks. Build if `benchmark` installed.

## Install ProxSuite from source

No ProxSuite apt package for ROS 2 Lyrical. Build `v0.7.3` from source first:

```bash
sudo apt install -y ninja-build g++ libeigen3-dev
git clone --depth 1 --branch v0.7.3 --recursive https://github.com/Simple-Robotics/proxsuite.git /tmp/proxsuite
cmake -S /tmp/proxsuite -B /tmp/proxsuite/build \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX="$HOME/.local/opt/proxsuite" \
      -DBUILD_TESTING=OFF \
      -DBUILD_PYTHON_INTERFACE=OFF \
      -DBUILD_WITH_VECTORIZATION_SUPPORT=OFF
cmake --build /tmp/proxsuite/build -j"$(nproc)"
cmake --install /tmp/proxsuite/build
rm -rf /tmp/proxsuite
```

## Get the sources

Create a workspace and import Arche, this tutorials repository and the arche-planning description repositories with vcstool:

```bash
mkdir -p ~/arche_ws/src && cd ~/arche_ws
git clone https://github.com/arche-planning/arche_tutorials.git src/arche_tutorials
vcs import src < src/arche_tutorials/arche_tutorials.repos
```

Arche lands in `src/arche`, the examples in `src/arche_tutorials/examples`.

## Build the full ROS 2 workspace

Run `colcon` from workspace root (parent of `src/`). Never inside `src/`.

```bash
source /opt/ros/lyrical/setup.bash
colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release
source install/setup.bash
```

ProxSuite or OMPL 2 in custom prefix? Export `CMAKE_PREFIX_PATH` before `colcon build`. Forget it → CMake no find `proxsuite`, build fail.

```bash
export CMAKE_PREFIX_PATH="$HOME/.local/opt/proxsuite:$CMAKE_PREFIX_PATH"
```

Check build with `colcon test`:

```bash
colcon test --event-handlers console_direct+
colcon test-result --verbose
```

## Low-memory build

Many cores, little RAM → build die. One `arche_core` compile job eat ~1.2 GB (Pinocchio + Eigen templates). Plain `colcon build` run `make -j$(nproc)`. 24 cores × 1.2 GB ≈ 29 GB. Box has 16 GB → OOM killer kill `cc1plus`. On WSL, whole VM die (`Wsl/Service/E_UNEXPECTED`).

Fix: use wrapper. Run from anywhere; it build at workspace root.

```bash
source /opt/ros/lyrical/setup.bash
export CMAKE_PREFIX_PATH="$HOME/.local/opt/proxsuite:$CMAKE_PREFIX_PATH"   # same as above
src/arche/tools/colcon_build.sh --cmake-args -DCMAKE_BUILD_TYPE=Release
src/arche/tools/colcon_build.sh --packages-select arche_core   # any colcon build args pass through
```

Wrapper do:

- Read free RAM (`MemAvailable`). Give 1.5 GB per compile job.
- Never more jobs than CPU cores. Never fewer than 1.
- 2 packages at once only if each get ≥ 2 jobs. Else 1 package.
- Set `MAKEFLAGS`, `CMAKE_BUILD_PARALLEL_LEVEL`, `--parallel-workers`. Add `--symlink-install`.

Examples:

| Free RAM | Jobs |
| -------- | ---- |
| 15 GB | 2 packages × `-j4` |
| 6 GB  | 2 packages × `-j2` |
| 3 GB  | 1 package × `-j2` |

Override:

| Variable | Default | Effect |
| -------- | ------- | ------ |
| `CMAKE_BUILD_PARALLEL_LEVEL` | from free RAM | Total compile jobs. Skip estimate. Standard CMake name. |
| `ARCHE_BUILD_JOBS` | unset | Same. Win if both set. |
| `ARCHE_GB_PER_JOB` | `1.5` | RAM budget per job. Still killed? Raise to `2.0`. |

Manual job count still capped at core count, but not checked against RAM. Too high → OOM again.

Build died? Check OOM:

```bash
sudo dmesg | grep -i "out of memory"
```

WSL user: give VM more RAM and swap in `%UserProfile%\.wslconfig`, then `wsl --shutdown`:

```ini
[wsl2]
memory=20GB
swap=16GB
```

Very small box (≤ 8 GB): add swap too. Slow build better than dead build.

## Build `arche_core` standalone

C++20 core build + test without ROS 2. Use own build dir (like `build-core`). Standalone CMake no clash with `colcon`'s `build/` tree.

```bash
cmake -S src/arche/arche_core -B build-core -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build-core
ctest --test-dir build-core --output-on-failure
```

Sanitizers (AddressSanitizer + UndefinedBehaviorSanitizer):

```bash
cmake -S src/arche/arche_core -B build-core-asan -G Ninja \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DARCHE_SANITIZE=ON
cmake --build build-core-asan
ctest --test-dir build-core-asan --output-on-failure
```

`ARCHE_SANITIZE=ON` → `arche_alloc_test` skipped. ASan replace `malloc`.

## Install the Python package

`arche_python` use `scikit-build-core` + `nanobind`. Compile `_arche` extension against `arche_core`.

```bash
pip install -e src/arche/arche_python
```

Optional extras: browser viz, Parquet logs, tests.

```bash
pip install -e "src/arche/arche_python[viser,parquet]"
pip install -e "src/arche/arche_python[test]"
```

Three CLI entry points:

- `arche-viser`: interactive 3D URDF / live-state viewer. Subcommands `setup`, `studio`, `benchmark`.
- `arche-studio`: TCP Studio + scene editing.
- `arche-benchmark`: benchmark runner + report aggregator.

## Next steps

- First motion plan, Python or ROS 2: [Your first plan](first_plan.md)
- Pick robot bringup or app: [Workflows](workflows.md)
- All CMake switches: [Build options](../how_to_guides/build_options.md)
