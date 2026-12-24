"""Neutral two-segment arm on a moving body, for limb_probe.py. argv: out.blend good|stretch|drift"""
import bpy, sys, math
from mathutils import Vector
out, kind = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
A = bpy.data.armatures.new('a'); o = bpy.data.objects.new('Rig', A); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
bpy.ops.object.mode_set(mode='EDIT'); E = A.edit_bones
def bone(n, h, t, p=None, con=False):
    b = E.new(n); b.head, b.tail = Vector(h), Vector(t); b.parent = E[p] if p else None; b.use_connect = con
bone('body', (0, 0, 0), (0, 0, 1)); bone('up', (.2, 0, 1), (.5, 0, 1), 'body'); bone('low', (.5, 0, 1), (.8, 0, 1), 'up', True); bone('hand', (.8, 0, 1), (.9, 0, 1), 'low', True); bone('idle', (2, 0, 0), (2, 0, .5)); bone('idle2', (2, 0, .5), (2, 0, 1), 'idle', True)
bpy.ops.object.mode_set(mode='POSE'); P = o.pose.bones
for b in P: b.rotation_mode = 'XYZ'
def key(b, f, z): P[b].rotation_euler.z = math.radians(z); P[b].keyframe_insert('rotation_euler', frame=f)
for f, x in ((1, 0), (40, 3)): P['body'].location.x = x; P['body'].keyframe_insert('location', frame=f)
for f, u, l in ((1, 0, 10), (10, 40, 90), (12, 40, 90), (13, -30, 5), (20, -30, 5), (30, -30, 5), (40, 0, 20)): key('up', f, u); key('low', f, l)
if kind == 'stretch':
    for f, s in ((1, 1), (15, 1), (17, 1.4), (19, 1)): P['low'].scale.y = s; P['low'].keyframe_insert('scale', frame=f)
if kind == 'drift': key('low', 25, 14)
c = bpy.data.objects.new('Cam', bpy.data.cameras.new('c')); c.location = (1, -8, 1); c.rotation_euler = (math.pi/2, 0, 0); sc.collection.objects.link(c); sc.camera = c
bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.wm.save_as_mainfile(filepath=out)
