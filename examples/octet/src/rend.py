"""rend.py -- out_prefix spp pct frames(comma|a-b) [png|exr] [nomb] [force]
Renders frames of build/shot.blend (resume-safe for exr)."""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
argv = sys.argv[sys.argv.index('--') + 1:]
out, spp, pct, fr = argv[0], int(argv[1]), int(argv[2]), argv[3]
fmt = argv[4] if len(argv) > 4 else 'png'
SEQ = int(os.environ.get('KAILLI_SEQ', '1'))
bpy.ops.wm.open_mainfile(filepath=f"{ROOT}/build/shot{os.environ.get('KAILLI_TAG', '' if SEQ == 1 else f'_s{SEQ}')}.blend")
gpu()
sc = bpy.context.scene
sc.cycles.samples = spp
sc.render.resolution_percentage = pct
if 'nomb' in argv: sc.render.use_motion_blur = False
frames = []
for part in fr.split(','):
    if '-' in part:
        a, b = part.split('-'); frames += list(range(int(a), int(b) + 1))
    else: frames.append(int(part))
ims = sc.render.image_settings
if fmt == 'exr':
    ims.media_type = 'IMAGE'; ims.file_format = 'OPEN_EXR'; ims.color_depth = '16'; ims.exr_codec = 'ZIP'; ims.color_mode = 'RGB'
else:
    ims.file_format = 'PNG'; ims.color_depth = '16' if 'png16' in argv else '8'
ext = 'exr' if fmt == 'exr' else 'png'
for f in frames:
    path = f'{out}_{f:04d}.{ext}'
    if os.path.exists(path) and os.path.getsize(path) > 1000 and 'force' not in argv:
        continue
    t0 = time.time(); sc.frame_set(f); sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('FRAME', f, '%.1fs' % (time.time() - t0), flush=True)
