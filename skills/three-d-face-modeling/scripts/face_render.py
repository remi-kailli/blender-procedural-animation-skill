"""Check renders of a head, a body or a whole character, identical from one character to the next.
In two steps, to hold the GPU for the images only (complete chain: face_pass.py):
  blender -b --factory-startup --python-exit-code 3 --python face_render.py -- MODULE.py mode [mode ...] --prepare SCENE.blend      (CPU)
  blender -b SCENE.blend --python-exit-code 3 --python face_render.py -- --render                                                   (GPU)
In one step, without --prepare: computes the forms, then renders.
modes: forms (grey, views of the sheet) | bands (striped reflections) | expressions (grey + eyes) | color | closeup | name of an expression

Each expression is built only once, then shown or hidden depending on the image.
A module whose objects stay in the scene and change pose (character already articulated) is rendered directly, image by image.

The MODULE provides:
  OUT      output folder
  EXPR     {name: settings}, the first one is the neutral expression (at least two)
  PALETTE  {part: color or dict(color=, tint=, amount=)}; one key per material used by head()
  EYES     parts kept in black and white in the grey renders: {'eye': .82, 'pupil': .008, ...}
  FRAME    dict(scale=width of the frame, z=height of the centre)
  VIEWS    [(name, rotation in degrees)] in the order of the grey sheet
  CLOSEUP  dict(scale=, x=, z=, expr=[...]) close-up of the eye and the corner of the mouth
  head(expression, mats, parent) -> objects; mats has the keys of PALETTE
  checks() optional: numeric checks, printed
OUT/renders.json records which version of the sources each image comes from; face_sheets.py refuses to mix them."""
import hashlib, importlib.util, json, math, os, sys, time
import bpy
from mathutils import Vector as V

args = sys.argv[sys.argv.index('--') + 1:]
HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ version of the sources
def sources(module):
    """fingerprint of every Python file of the project and the kit loaded by the module"""
    roots = {os.path.normcase(os.path.dirname(os.path.abspath(p))) for p in (module, __file__)}
    files = {os.path.abspath(module)}
    for m in list(sys.modules.values()):
        p = getattr(m, '__file__', None)
        if p and p.endswith('.py') and os.path.normcase(os.path.dirname(os.path.abspath(p))) in roots:
            files.add(os.path.abspath(p))
    files.discard(os.path.abspath(__file__))
    return {p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16] for p in sorted(files)}


def record(out, name, src):
    p = os.path.join(out, 'renders.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError):
        d = dict(images={}, versions={})
    v = hashlib.sha256(json.dumps(src, sort_keys=True).encode()).hexdigest()[:12]
    d['versions'][v] = src
    d['images'][name] = v
    d['versions'] = {k: s for k, s in d['versions'].items() if k in d['images'].values()}
    with open(p + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=1)
    os.replace(p + '.tmp', p)


# ------------------------------------------------------------------ render
def device(sc):
    sc.render.engine = 'CYCLES'
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try:
            pr.compute_device_type = t
            pr.get_devices()
            if [d for d in pr.devices if d.type != 'CPU']:
                for d in pr.devices:
                    d.use = d.type != 'CPU'
                sc.cycles.device = 'GPU'
                break
        except Exception:
            pass
    if hasattr(sc.cycles, 'denoising_use_gpu'):                # otherwise denoising runs on the CPU and takes longer than the image
        sc.cycles.denoising_use_gpu = sc.cycles.device == 'GPU'
    print('RENDER on', sc.cycles.device)


def shoot(sc, s, out, src, built, n):
    cam = sc.camera
    cam.data.ortho_scale, cam.location = s['scale'], (s['x'], -4, s['z'])
    sc.world.node_tree.nodes['background'].inputs[1].default_value = s['background']
    sc.cycles.samples, sc.cycles.use_denoising = s['samples'], s['samples'] > 48
    sc.render.filepath = os.path.join(out, s['name'] + '.png')
    t = time.time()
    bpy.ops.render.render(write_still=True)
    record(out, s['name'], src)
    print(f"RENDER {s['name']}: build {built:.1f}s, image {time.time() - t:.1f}s, {n} vertices", flush=True)


def render_prepared(sc):
    """prepared scene: one root per expression, the forms are already there"""
    plan = json.loads(sc['plan'])
    device(sc)
    mats = {k: {s: bpy.data.materials[n] for s, n in d.items()} for k, d in plan['mats'].items()}
    for s in plan['shots']:
        n = 0
        for key, names in plan['objects'].items():
            for name in names:
                o = bpy.data.objects[name]
                o.hide_render = key != s['key']
                if key == s['key']:
                    n += len(o.data.vertices)
                    for i, piece in enumerate(plan['pieces'][name]):
                        if piece:
                            o.data.materials[i] = mats[s['look']][piece]
        bpy.data.objects[plan['roots'][s['key']]].rotation_euler = (0, 0, math.radians(s['yaw']))
        shoot(sc, s, plan['out'], plan['sources'], 0, n)


if args[0] == '--render':
    sc = bpy.context.scene
    if 'plan' in sc:
        render_prepared(sc)
        raise SystemExit(0)
    args = json.loads(sc['direct'])                            # articulated module: nothing could be prepared
prepare = args[args.index('--prepare') + 1] if '--prepare' in args else None
if prepare:
    del args[args.index('--prepare'):args.index('--prepare') + 2]

# ------------------------------------------------------------------ module and scene
sys.path[:0] = [HERE, os.path.dirname(os.path.abspath(args[0]))]
from face_kit import matte
spec = importlib.util.spec_from_file_location('head_module', args[0])
T = importlib.util.module_from_spec(spec)
bpy.ops.wm.read_factory_settings(use_empty=True)
spec.loader.exec_module(T)
SRC = sources(args[0])
OUT = os.path.abspath(T.OUT)
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene


def bands():
    m = bpy.data.materials.new('bands')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    g, s, mu, si, gt = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMath'), N('ShaderNodeMath'), N('ShaderNodeMath')
    mu.operation, si.operation, gt.operation = 'MULTIPLY', 'SINE', 'GREATER_THAN'
    mu.inputs[1].default_value, gt.inputs[1].default_value = 34, 0
    e, o = N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial')
    L(g.outputs['Normal'], s.inputs[0]), L(s.outputs['Z'], mu.inputs[0]), L(mu.outputs[0], si.inputs[0])
    L(si.outputs[0], gt.inputs[0]), L(gt.outputs[0], e.inputs['Color']), L(e.outputs[0], o.inputs[0])
    return m


GREY = matte('grey', .40)
FULL = {k: GREY for k in T.PALETTE}
EYES = dict(FULL, **{k: matte('g_' + k, v) for k, v in T.EYES.items()})
COL = {k: matte('c_' + k, **(v if isinstance(v, dict) else dict(color=v))) for k, v in T.PALETTE.items()}
LOOKS = dict(grey=FULL, eyes=EYES, color=COL, bands=FULL)
if 'bands' in args[1:]:
    z = bands()
    LOOKS['bands'] = {k: z for k in FULL}

w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.name = 'background'
bg.inputs[0].default_value = (1, 1, 1, 1)
for loc, e, s in (((-1.3, -1.9, 2.7), 66, 1.3), ((2.0, -1.6, .8), 6, 2.0), ((0, 2.0, 1.8), 14, 1.5)):
    d = bpy.data.lights.new('l', 'AREA')
    d.energy, d.size = e, s
    o = bpy.data.objects.new('l', d)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V((0, 0, .25)) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.cameras.new('c')
co = bpy.data.objects.new('c', cam)
sc.collection.objects.link(co)
sc.camera = co
cam.type = 'ORTHO'
co.rotation_euler = (math.pi / 2, 0, 0)
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'                   # a filmic transform would wash out vivid flat colors
sc.render.resolution_x, sc.render.resolution_y = 1000, 720

# ------------------------------------------------------------------ list of images
first = next(iter(T.EXPR))
shots = []


def add(expr, look, yaw, name, samples=96, frame=None, background=.42):
    scale, x, z = frame or (T.FRAME['scale'], 0, T.FRAME['z'])
    clay = look in ('grey', 'bands')                          # clay: the module drops the pupils there, so the form differs from the color render
    shots.append(dict(expr=expr, look=look, yaw=yaw, name=name, samples=samples, scale=scale, x=x, z=z, background=background, key=('clay ' if clay else '') + expr))


for m in args[1:]:
    if m == 'forms':
        for n, y in T.VIEWS:
            add(first, 'grey', y, 'grey_' + n)
    elif m == 'bands':
        for n, y in T.VIEWS:
            add(first, 'bands', y, 'bands_' + n, 24)
    elif m == 'expressions':
        for e in T.EXPR:
            add(e, 'eyes', 0, 'expr_' + e)
    elif m == 'color':
        for e in T.EXPR:
            add(e, 'color', 0, 'color_' + e, background=.62)
        add(list(T.EXPR)[1], 'color', 28, 'color_three_quarter', background=.62)
        add(first, 'color', -55, 'color_side', background=.62)
    elif m == 'closeup':
        for e in T.CLOSEUP['expr']:
            add(e, 'eyes', 0, 'closeup_' + e, frame=(T.CLOSEUP['scale'], T.CLOSEUP['x'], T.CLOSEUP['z']))
    elif m in T.EXPR:
        add(m, 'color', 0, 'color_' + m)
    else:
        raise SystemExit('unknown mode: ' + m)

if hasattr(T, 'checks') and '--render' not in sys.argv:
    T.checks()


# ------------------------------------------------------------------ construction
def build(s, mats):
    r = bpy.data.objects.new('root', None)
    sc.collection.objects.link(r)
    t = time.time()
    O = [o for o in T.head(s['expr'], mats, r) if o]
    return r, O, time.time() - t


def erase(r, O):
    for o in O:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
    bpy.data.objects.remove(r)


def direct():
    """one construction per image: the only safe way when the same objects change pose"""
    device(sc)
    for s in shots:
        r, O, t = build(s, LOOKS[s['look']])
        r.rotation_euler = (0, 0, math.radians(s['yaw']))
        n = sum(len(o.data.vertices) for o in O)
        shoot(sc, s, OUT, SRC, t, n)
        erase(r, O)


def articulated(O):
    """some forms stay in the scene without being returned by head(), or depend on a skeleton"""
    known = {o.name for o in O}
    return any(o.type == 'MESH' and o.name not in known for o in bpy.data.objects) or any(o.modifiers or o.data.shape_keys for o in O)


if prepare or '--render' not in sys.argv:
    plan = dict(out=OUT, sources=SRC, shots=shots, roots={}, objects={}, pieces={}, mats={k: {p: m.name for p, m in d.items()} for k, d in LOOKS.items()})
    t0 = time.time()
    moving = False
    for s in shots:
        if s['key'] in plan['roots']:
            continue
        mats = FULL if s['key'].startswith('clay ') else COL
        piece = {m.name: k for k, m in mats.items()}
        r, O, t = build(s, mats)
        if not plan['roots'] and articulated(O):
            moving = True
            break
        plan['roots'][s['key']], plan['objects'][s['key']] = r.name, [o.name for o in O]
        for o in O:
            o.hide_render = True
            plan['pieces'][o.name] = [piece.get(m.name) if m else None for m in o.data.materials]
        print(f"FORM {s['key']}: {t:.1f}s", flush=True)
    SRC.update({p: h for p, h in sources(args[0]).items() if p not in SRC})      # modules loaded during construction
    if moving:
        print('ARTICULATED MODULE: direct render, the GPU stays reserved during construction')
        if prepare:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.context.scene['direct'] = json.dumps([os.path.abspath(args[0])] + args[1:])
        else:
            erase(r, O)
            direct()
    else:
        sc['plan'] = json.dumps(plan)
        print(f"FORMS {len(plan['roots'])} constructions for {len(shots)} images in {time.time() - t0:.0f}s", flush=True)
        if not prepare:
            render_prepared(sc)
    if prepare:
        for m in bpy.data.materials:
            m.use_fake_user = True                             # a material not assigned yet would be lost on saving
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(prepare), compress=False)
        print('READY', os.path.abspath(prepare), f'{os.path.getsize(prepare) / 1e6:.0f} MB')
else:
    direct()
