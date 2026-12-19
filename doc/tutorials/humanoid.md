# Humanoid whole-body IK

Compute a whole-body IK step for the 29-DoF Unitree G1 humanoid with both ankles constrained.

## Run the example

```bash
python3 src/arche_tutorials/examples/python/humanoid.py
```

```{literalinclude} ../../examples/python/humanoid.py
:language: python
```

## ROS 2 bringup note

In `arche_bringup`, `robot:=humanoid` launches the Unitree G1 with a **pinned fixed base** (`base_type: "fixed"`), claiming all 29 actuated joints and configuring the `left_arm` group to track `left_rubber_hand`.
