
import bpy, json, sys
f = int(sys.argv[sys.argv.index('--') + 1]); sc = bpy.context.scene; sc.frame_set(f); d = {}
for n in ('Shoulder_L', 'Elbow_L', 'Wrist_L', 'Shoulder_R', 'Elbow_R', 'Wrist_R'):
    d[n] = list(bpy.data.objects[n].rotation_quaternion)
d['Neck'] = [round(x * 57.2958, 3) for x in bpy.data.objects['Neck'].rotation_euler]
p = bpy.data.objects['Pelvis']; d['Pelvis'] = [list(p.location), [x * 57.2958 for x in p.rotation_euler], list(p.scale)]
_a = sys.argv[sys.argv.index('--') + 1:]; _out = _a[1] if len(_a) > 1 else 'build/seq1_end.json'
json.dump(d, open(_out, 'w'), indent=1); print('END', d)
