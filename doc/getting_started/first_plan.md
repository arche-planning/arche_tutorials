# Your first plan

This page shows how to run your first motion plan in Python and in ROS 2.

## Plan in Python

Run the bundled OMPL example from the workspace root:

```bash
python3 src/arche_tutorials/examples/python/ompl.py
```

```{literalinclude} ../../examples/python/ompl.py
:language: python
```

## Plan in ROS 2 (mock FR3)

Launch the default Franka Research 3 (`fr3`) bringup with mock hardware:

```bash
source install/setup.bash
ros2 launch arche_bringup arche.launch.py robot:=fr3 use_mock_hardware:=true
```

This starts `robot_state_publisher`, `ros2_control_node` with `joint_state_broadcaster` and `arche_controller`, the lifecycle-managed `arche_node`, and `nav2_lifecycle_manager`.

In a second terminal, run the arm-only demo client:

```bash
source install/setup.bash
ros2 run arche_examples arm_only_demo
```

Or send goals directly to `arche_node` actions (see [ROS 2 API](https://github.com/ipa-vsp/arche/blob/main/docs/api/ros2.md)).

## Next steps

- Explore the other robot configurations: [Workflows](workflows.md)
- Follow step-by-step code walkthroughs: [Tutorials](../tutorials/index.md)
