# Installation

Arche has three parts: the C++20 core library (`arche_core`), the Python package (`arche_python`), and the ROS 2 Lyrical packages.

## System requirements

- Linux (x86_64 or arm64) with a C++20 compiler (GCC 12+ or Clang 16+).
- CMake 3.22+ and Ninja.
- Pinocchio 4 and coal.
- ProxSuite (sparse and dense QP solver).
- OMPL 2 (`find_package(ompl 2 CONFIG REQUIRED)`).
- TinyXML-2, Expat and `nlohmann_json`.
- Python 3.10+ for `arche_python` and the Viser tools.
- ROS 2 Lyrical (optional). It is needed for `arche_ros2`, `arche_msgs`, `arche_bringup` and the simulation packages.

Optional dependencies, enabled at configure time:

- **Ruckig** (`-DARCHE_WITH_RUCKIG=ON`): jerk-limited online trajectory generation.
- **OSQP 1.x** (`-DARCHE_WITH_OSQP=ON`): OSQP backend for TrajOpt.
- **VAMP** (`-DARCHE_WITH_VAMP=ON`): SIMD sampling planners for the Panda.
- **GoogleTest** (`-DBUILD_TESTING=ON`, the default): unit and allocation tests.
- **Google Benchmark**: C++ microbenchmarks, built when `benchmark` is installed.

## Install ProxSuite from source

ROS 2 Lyrical has no ProxSuite apt package. Build `v0.7.3` from source first:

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
vcs import --recursive src < src/arche_tutorials/arche_tutorials.repos
```

Arche lands in `src/arche` and the examples in `src/arche_tutorials/examples`. `--recursive` also fetches the Git submodule `src/arche/assets/franka_description`, which the FR3 and mobile manipulator bringups need.

## Build the ROS 2 workspace

Run `colcon` from the workspace root (the parent of `src/`), never inside `src/`.

```bash
source /opt/ros/lyrical/setup.bash
export CMAKE_PREFIX_PATH="$HOME/.local/opt/proxsuite:$CMAKE_PREFIX_PATH"
colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release
source install/setup.bash
```

If ProxSuite or OMPL 2 are installed in a custom prefix, `CMAKE_PREFIX_PATH` must include it before `colcon build`, otherwise CMake cannot find `proxsuite` and the build fails.

Check the build with `colcon test`:

```bash
colcon test --event-handlers console_direct+
colcon test-result --verbose
```

## Low-memory build

On machines with many cores and little RAM the build can run out of memory. One `arche_core` compile job needs about 1.2 GB (Pinocchio and Eigen templates), and a plain `colcon build` runs `make -j$(nproc)`: 24 cores × 1.2 GB ≈ 29 GB. On a 16 GB machine the OOM killer stops `cc1plus`; on WSL the whole VM can stop (`Wsl/Service/E_UNEXPECTED`).

Use the wrapper instead. It can be run from any directory and always builds at the workspace root:

```bash
source /opt/ros/lyrical/setup.bash
export CMAKE_PREFIX_PATH="$HOME/.local/opt/proxsuite:$CMAKE_PREFIX_PATH"
src/arche/tools/colcon_build.sh --cmake-args -DCMAKE_BUILD_TYPE=Release
src/arche/tools/colcon_build.sh --packages-select arche_core   # other colcon build arguments pass through
```

The wrapper:

- reads the free RAM (`MemAvailable`) and budgets 1.5 GB per compile job;
- never uses more jobs than CPU cores, and at least one;
- builds two packages in parallel only if each gets at least two jobs, otherwise one;
- sets `MAKEFLAGS`, `CMAKE_BUILD_PARALLEL_LEVEL` and `--parallel-workers`, and adds `--symlink-install`.

Examples:

| Free RAM | Jobs |
| -------- | ---- |
| 15 GB | 2 packages × `-j4` |
| 6 GB  | 2 packages × `-j2` |
| 3 GB  | 1 package × `-j2` |

Overrides:

| Variable | Default | Effect |
| -------- | ------- | ------ |
| `CMAKE_BUILD_PARALLEL_LEVEL` | from free RAM | Total compile jobs; skips the estimate. Standard CMake name. |
| `ARCHE_BUILD_JOBS` | unset | Same as above; wins if both are set. |
| `ARCHE_GB_PER_JOB` | `1.5` | RAM budget per job. Raise to `2.0` if jobs are still killed. |

A manual job count is still capped at the core count but is not checked against RAM, so a value that is too high can run out of memory again.

If a build stopped, check for an OOM kill:

```bash
sudo dmesg | grep -i "out of memory"
```

On WSL, give the VM more RAM and swap in `%UserProfile%\.wslconfig`, then run `wsl --shutdown`:

```ini
[wsl2]
memory=20GB
swap=16GB
```

On very small machines (8 GB or less) add swap as well: a slow build is better than a failed one.

## Build `arche_core` standalone

Build and test the C++20 core without ROS 2. Use a separate build directory (such as `build-core`) so the standalone CMake tree does not clash with the `colcon` `build/` tree.

```bash
cmake -S src/arche/arche_core -B build-core -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build-core
ctest --test-dir build-core --output-on-failure
```

With AddressSanitizer and UndefinedBehaviorSanitizer:

```bash
cmake -S src/arche/arche_core -B build-core-asan -G Ninja \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DARCHE_SANITIZE=ON
cmake --build build-core-asan
ctest --test-dir build-core-asan --output-on-failure
```

With `ARCHE_SANITIZE=ON`, `arche_alloc_test` is skipped because ASan replaces `malloc`.

## Install the Python package

`arche_python` uses `scikit-build-core` and `nanobind` to compile the `_arche` extension against `arche_core`.

```bash
pip install -e src/arche/arche_python
```

Optional extras for browser visualisation, Parquet logs and tests:

```bash
pip install -e "src/arche/arche_python[viser,parquet]"
pip install -e "src/arche/arche_python[test]"
```

The package installs three command-line tools:

- `arche-viser`: interactive 3D URDF and live-state viewer, with the subcommands `setup`, `studio` and `benchmark`.
- `arche-studio`: TCP Studio and scene editing.
- `arche-benchmark`: benchmark runner and report aggregator.

## Next steps

- First motion plan, in Python or ROS 2: [Your first plan](first_plan.md)
- Choose a robot bringup or application: [Workflows](workflows.md)
- Every launch file and its arguments: [Launch files](../how_to_guides/launch_files.md)
- All CMake switches: [Build options](../how_to_guides/build_options.md)
