"""Decor contrast test: blender -b build/shot_sN.blend -P build/decor_test.py -- <frame> <variant> <out.png>
variant: cur | A (cool blue-grey wall, cool rim) | B (dark teal wall, strong cool rim, 4:1 key/fill)"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
f, var, out = int(a[0]), a[1], a[2]
sc = bpy.context.scene


def rgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


def set_base(mat_name, col):
    m = bpy.data.materials.get(mat_name)
    if not m: print('no mat', mat_name); return
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED' and not n.inputs['Base Color'].is_linked:
            n.inputs['Base Color'].default_value = col


def light(name, energy=None, col=None):
    o = bpy.data.objects.get(name)
    if not o: print('no light', name); return
    if energy is not None:
        if o.data.animation_data: o.data.animation_data_clear()
        o.data.energy = energy
    if col is not None: o.data.color = col[:3]


V = {
    'A': dict(wall='7d8a99', world='8c97a6', wallL=(70, 'cfe0ff'), rim=(320, 'cfe2ff'), fill=22, key=None),
    'B': dict(wall='3c5a63', world='4a6670', wallL=(45, 'b8d8e8'), rim=(420, 'bcd8ff'), fill=14, key=470),
}
if var in V:
    v = V[var]
    set_base('Wall', rgb(v['wall']))
    w = sc.world.node_tree.nodes['Background']; w.inputs[0].default_value = rgb(v['world'])
    light('Wall', v['wallL'][0], rgb(v['wallL'][1]))
    light('Rim', v['rim'][0], rgb(v['rim'][1]))
    light('Fill', v['fill'])
    if v['key']: light('Key', v['key'])
sc.frame_set(f)
sc.render.resolution_percentage = 50
sc.cycles.samples = 48
sc.render.filepath = out
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('DONE', out)
