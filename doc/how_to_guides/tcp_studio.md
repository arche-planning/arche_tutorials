# TCP Studio

`arche-studio` is a browser workspace for authoring robot scenes, placing TCP waypoints, solving IK, and validating studio configurations.

## Run

```bash
pip install -e "src/arche/arche_python[viser]"
arche-studio --help
```

Sample studio configurations are included in `examples/studio/` of the arche repository:

- `examples/studio/redundant_arm/robot.yaml` and `redundant_arm_scene.yaml`
- `examples/studio/mobile_manipulator/robot.yaml`
- `examples/studio/floating_base/robot.yaml`
- `examples/studio/generate.py` to regenerate sample fixtures
