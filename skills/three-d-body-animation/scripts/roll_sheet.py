"""Render an extremity (hand, foot, head) under several rotations, in the shot camera, to choose the one of the reference.

blender -b scene.blend --python roll_sheet.py -- --armature NAME --frame 40 --bone CONTROL [--follow CHILD]
        --axis bone|x|y|z --angles=-60,-40,-20,0,20,40,60 --size 0.08 --out folder

--axis bone: around the bone (forearm, shin). x, y, z: around an axis of the armature (head).
--follow: child control to carry along if the rig does not. --size: half width of the crop, fraction of the image width.
Saves nothing in the scene. The action is detached during the render: otherwise the render evaluates the keys again and all thumbnails are identical.
"""
import argparse
import hashlib
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Quaternion, Vector

p = argparse.ArgumentParser()
for n in ("armature", "bone", "out"):
    p.add_argument("--" + n, required=True)
p.add_argument("--frame", type=int, required=True)
p.add_argument("--follow")
p.add_argument("--axis", default="bone", choices=("bone", "x", "y", "z"))
p.add_argument("--angles", default="-60,-40,-20,0,20,40,60")
p.add_argument("--size", type=float, default=.08)
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
sc, vl = bpy.context.scene, bpy.context.view_layer
arm = bpy.data.objects[a.armature]
pose = arm.pose.bones
sc.frame_set(a.frame)
keep = {b.name: b.matrix_basis.copy() for b in pose}
ad = arm.animation_data
if ad and ad.action:
    ad.action = None
if ad:
    for t in ad.nla_tracks:
        t.mute = True
r = sc.render
r.use_border = r.use_crop_to_border = True
r.image_settings.file_format = "PNG"
os.makedirs(a.out, exist_ok=True)
hashes = set()
angles = [float(x) for x in a.angles.split(",")]
for d in angles:
    for b in pose:
        b.matrix_basis = keep[b.name]
    vl.update()
    b = pose[a.bone]
    f = pose[a.follow] if a.follow else None
    M, H, q = b.matrix.copy(), f.matrix.copy() if f else None, b.head.copy()
    ax = (b.tail - b.head).normalized() if a.axis == "bone" else Vector([float(c == a.axis) for c in "xyz"])
    R = Matrix.Translation(q) @ Quaternion(ax, math.radians(d)).to_matrix().to_4x4() @ Matrix.Translation(-q)
    b.matrix = R @ M
    vl.update()
    if f:
        f.matrix = R @ H
        vl.update()
    c = world_to_camera_view(sc, sc.camera, arm.matrix_world @ (f or b).tail)
    v = a.size * r.resolution_x / r.resolution_y
    r.border_min_x, r.border_max_x = max(0, c.x - a.size), min(1, c.x + a.size)
    r.border_min_y, r.border_max_y = max(0, c.y - v), min(1, c.y + v)
    r.filepath = os.path.join(os.path.abspath(a.out), f"{a.bone}_{a.frame}_{d:+.0f}.png")
    bpy.ops.render.render(write_still=True)
    hashes.add(hashlib.sha256(open(r.filepath, "rb").read()).hexdigest())
if len(hashes) < len(set(angles)):
    raise SystemExit("REVISE identical thumbnails: the rotation does not reach the render (constraint, driver or wrong control)")
print("SHEET", len(hashes), "rotations in", a.out)
