# Setup wizard

`arche.viser.setup` provides a browser-based setup wizard for importing URDF/SRDF models, checking collision pairs, and generating Arche robot configurations.

## Usage

Install the Viser extra (`pip install -e "src/arche/arche_python[viser]"`) and launch the wizard from the CLI:

```bash
arche-viser setup --help
```

For programmatic usage, see `src/arche/arche_python/arche/viser/setup/` and `src/arche/arche_python/tests/viser/test_setup_session.py`.
