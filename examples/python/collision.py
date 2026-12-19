"""Compare an empty scene snapshot with one containing a sphere at the tool."""

import arche
from _arm import arm

model, q = arm()
kin = arche.Kinematics(model)
kin.update(q)
scene = arche.Scene()
empty = scene.snapshot()
scene.add("ball", [arche.Shape.sphere(0.06, kin.frame_pose("tip"))])
assert arche.CollisionChecker(model, empty).is_valid(q)
report = arche.CollisionChecker(model, scene.snapshot()).check(q)
assert report.in_collision
for contact in report.contacts:
    print(contact.a, "touches", contact.b)
