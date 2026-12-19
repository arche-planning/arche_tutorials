# Benchmarks

Arche includes both Python planner benchmark suites (`arche-benchmark`) and C++ microbenchmarks (`arche_benchmarks`).

## Planner benchmark suites (`arche-benchmark`)

Sample suites live in `examples/benchmark/` of the arche repository:

- `redundant_arm.yaml`
- `mobile_manipulator.yaml`
- `floating_base.yaml`

Run a suite and inspect results:

```bash
arche-benchmark --help
```

When `arche-python[viser]` is installed, you can also inspect aggregated benchmark reports in the browser (`arche.viser.benchmark`).

## C++ microbenchmarks

When Google Benchmark (`benchmark`) is installed and `BUILD_TESTING=ON`, `arche_core` builds the `arche_benchmarks` executable:

```bash
./build-core/arche_benchmarks
```
