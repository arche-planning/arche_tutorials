# arche_tutorials

Read the manual online: https://arche-planning.github.io/arche_tutorials/

Examples and user guides for [Arche](https://github.com/ipa-vsp/arche), in the spirit of `moveit2_tutorials`:
the arche repository keeps the library, its API reference, architecture and research reports; this repository holds
what a user runs and reads.

| Path | Contents |
|---|---|
| `index.md`, `doc/` | Sphinx (MyST) manual: getting started, tutorials, how-to guides, concepts |
| `examples/python/` | Standalone Python scripts the tutorials include |
| `examples/arche_examples/` | ROS 2 demo clients (`arm_only_demo`, `mobile_manipulator_demo`) |
| `examples/arche_controller_sim/` | FR3 mock and MuJoCo simulation launch files |
| `arche_tutorials.repos` | vcstool file: Arche and the arche-planning description, scene and simulation repositories |

## Workspace

```bash
mkdir -p ~/arche_ws/src && cd ~/arche_ws
git clone https://github.com/arche-planning/arche_tutorials.git src/arche_tutorials
vcs import src < src/arche_tutorials/arche_tutorials.repos
```

Then follow `doc/getting_started/installation.md`.

## Build the manual

```bash
python3 -m pip install -r requirements.txt
python3 -m sphinx -W --keep-going -b html . _build/html
```
