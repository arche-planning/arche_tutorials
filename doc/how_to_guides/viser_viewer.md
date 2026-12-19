# Viser viewer

`arche-viser` opens an interactive 3D URDF robot viewer in your browser (`demo` mode or live `ros` joint-state streaming).

## Install

```bash
pip install -e "src/arche/arche_python[viser]"
```

## Run

```bash
arche-viser --help
```

Use `arche.viser.app`, `arche.viser.scene`, and `arche.viser.stream` from Python scripts to render URDF models and stream joint states to a live browser session. `arche-viser` also provides `setup`, `studio`, and `benchmark` subcommands.
