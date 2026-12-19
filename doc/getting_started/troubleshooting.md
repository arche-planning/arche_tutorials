# Troubleshooting

## CMake cannot find ProxSuite or OMPL 2

`arche_core` requires `proxsuite` and `ompl 2` (`CONFIG` mode). If they are installed outside standard system prefixes, set `CMAKE_PREFIX_PATH` before running `cmake` or `colcon build`:

```bash
export CMAKE_PREFIX_PATH="/path/to/proxsuite:/path/to/ompl2:$CMAKE_PREFIX_PATH"
```

## `ARCHE_WITH_OSQP` or `ARCHE_WITH_RUCKIG` errors

Optional backends are off by default. If you request `qp_backend="osqp"` in `TrajOptPlanner` without building with `-DARCHE_WITH_OSQP=ON`, Arche throws `ErrorCode::Unsupported`. Rebuild with the matching CMake switch enabled.

## `arche_alloc_test` does not run with `ARCHE_SANITIZE=ON`

This is expected. `arche_alloc_test` overrides `malloc` to verify zero allocations in the real-time control tick. AddressSanitizer owns `malloc`, so `CMakeLists.txt` disables `arche_alloc_test` when `ARCHE_SANITIZE=ON`.

## `mobile_manipulator` base does not move in mock bringup

`arche_bringup/launch/arche.launch.py` always passes `fixed_wheels:=true` when expanding the MPO-700 xacro. You can plan whole-body trajectories and move the arm, but base execution requires an external odometry source and velocity controller listening to `cmd_vel`.

## `robot_ip` error when `use_mock_hardware:=false`

For `fr3` and `mobile_manipulator`, `arche.launch.py` requires a valid IPv4/IPv6 address or hostname in `robot_ip:=<addr>` when `use_mock_hardware:=false`.

## Sphinx build fails on warnings

The documentation build treats warnings as errors (`-W`). Check for broken relative links or missing files in `toctree` blocks.
