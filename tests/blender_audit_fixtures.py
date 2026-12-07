"""Build tiny .blend fixtures for test_blender_scene_audit.py (run inside Blender, CPU, no render).

  "<blender>" --background --factory-startup --disable-autoexec --python-exit-code 2 \
      --python blender_audit_fixtures.py -- --out "<new_dir>"

Nothing is baked or rendered; every file is saved inside --out, which must not exist yet.
The Python driver expressions below are stored as text only: the audit must report them
without evaluating them (it runs with --disable-autoexec).
"""
import os
import struct
import sys
import zlib

import bpy

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(argv[argv.index('--out') + 1])
os.makedirs(OUT)  # fails if it exists: never reuse a folder
PY_EXPR = '__import__("os").getcwd() and 1.0'


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def save(name):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + '.blend'))


def png(path):
    """Write a valid 1x1 PNG with the standard library only."""
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    raw = zlib.compress(b'\x00\xff\x00\x00')
    with open(path, 'wb') as stream:
        stream.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
                     + chunk(b'IDAT', raw) + chunk(b'IEND', b''))


def add(sc, name, data):
    ob = bpy.data.objects.new(name, data)
    sc.collection.objects.link(ob)
    return ob


def driver(idb, prop, expression):
    idb[prop] = 0.0
    fc = idb.driver_add(f'["{prop}"]')
    fc.driver.type = 'SCRIPTED'
    fc.driver.expression = expression
    return fc


sc = reset()
add(sc, 'cube', bpy.data.meshes.new('cube'))
save('clean')

sc = reset()
arm = bpy.data.armatures.new('rig')
add(sc, 'rig', arm)
driver(arm, 'p', PY_EXPR)
save('armature_python_driver')

sc = reset()
cu = bpy.data.curves.new('path', 'CURVE')
add(sc, 'path', cu)
driver(cu, 'p', PY_EXPR)
save('curve_python_driver')

sc = reset()
mat = bpy.data.materials.new('mat')
mat.use_nodes = True
node = mat.node_tree.nodes.new('ShaderNodeValue')
fc = node.outputs[0].driver_add('default_value')
fc.driver.type = 'SCRIPTED'
fc.driver.expression = PY_EXPR
me = bpy.data.meshes.new('m')
me.materials.append(mat)
add(sc, 'm', me)
save('nodetree_python_driver')

sc = reset()
arm = bpy.data.armatures.new('rig')
add(sc, 'rig', arm)
driver(arm, 'p', 'frame * 2')
save('simple_expression_driver')

sc = reset()
vol = bpy.data.volumes.new('smoke')
vol.filepath = os.path.join(OUT, 'does_not_exist.vdb')
add(sc, 'smoke', vol)
save('missing_vdb')

sc = reset()
with open(os.path.join(OUT, 'present.vdb'), 'wb') as stream:
    stream.write(b'placeholder bytes; the audit checks existence, not content')
vol = bpy.data.volumes.new('smoke')
vol.filepath = os.path.join(OUT, 'present.vdb')
add(sc, 'smoke', vol)
save('external_vdb_present')

sc = reset()
snd = bpy.data.sounds.load(os.path.join(OUT, 'does_not_exist.wav'), check_existing=False)
snd.use_fake_user = True
save('missing_sound')

sc = reset()
add(sc, 'title', bpy.data.curves.new('title', 'FONT'))
save('builtin_font')

sc = reset()
png(os.path.join(OUT, 'seq_0001.png'))
img = bpy.data.images.load(os.path.join(OUT, 'seq_0001.png'))
img.source = 'SEQUENCE'
img.use_fake_user = True
save('image_sequence')

sc = reset()
bpy.ops.mesh.primitive_cube_add()
md = bpy.context.active_object.modifiers.new('fluid', 'FLUID')
md.fluid_type = 'DOMAIN'
md.domain_settings.cache_directory = '//fluid_cache_unbaked'
save('unbaked_fluid_replay')
md.domain_settings.cache_type = 'MODULAR'
save('unbaked_fluid_modular')

sc = reset()
bpy.ops.mesh.primitive_grid_add()
bpy.context.active_object.modifiers.new('cloth', 'CLOTH')
save('unbaked_cloth')

sc = reset()
bpy.ops.mesh.primitive_plane_add()
nm = bpy.context.active_object.modifiers.new('gn', 'NODES')
tree = bpy.data.node_groups.new('sim', 'GeometryNodeTree')
tree.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
tree.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
gi, go = tree.nodes.new('NodeGroupInput'), tree.nodes.new('NodeGroupOutput')
si, so = tree.nodes.new('GeometryNodeSimulationInput'), tree.nodes.new('GeometryNodeSimulationOutput')
si.pair_with_output(so)
tree.links.new(gi.outputs[0], si.inputs[0])
tree.links.new(si.outputs[1], so.inputs[1])
tree.links.new(so.outputs[0], go.inputs[0])
nm.node_group = tree
save('geometry_nodes_simulation')

print('FIXTURES_DONE ' + OUT)
sys.stdout.flush()
