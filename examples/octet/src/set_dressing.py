"""set_dressing.py -- background props for the Kailli desk shot (agent A).
Called from robot.py:  import set_dressing; set_dressing.build(globals())
Adds: a cream retro monitor typing + scrolling original code, a terracotta potted plant whose leaves sway,
a sage desk lamp washing the wall with a warm pool, a pencil cup, sticky notes and a cable.
Everything sits behind the robot (y >= 0.8), so the f/2.2 DOF keeps it soft and secondary."""
import os, re, math
import numpy as np

# ------------------------------------------------------------------ original code shown on the monitor
CODE = '''\
# kailli/motion.py -- tiny procedural animation helpers
import math
from dataclasses import dataclass, field


@dataclass
class Spring:
    """critically damped follow-through for antennas and arms"""
    freq: float = 3.2
    damp: float = 0.42
    pos: float = 0.0
    vel: float = 0.0

    def step(self, target, dt=1 / 24):
        w = 2 * math.pi * self.freq
        acc = w * w * (target - self.pos) - 2 * self.damp * w * self.vel
        self.vel += acc * dt
        self.pos += self.vel * dt
        return self.pos


def ease_out(t, power=3):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** power


def wave_hand(frame, start=40, beats=3, amp=28.0):
    """hello wave: a few eased swings, the last one smaller"""
    if frame < start:
        return 0.0
    t = (frame - start) / 24.0
    decay = ease_out(1 - t / beats, 2)
    return amp * math.sin(t * math.pi * 2.4) * decay


@dataclass
class Blink:
    every: float = 2.6
    length: int = 4
    seed: int = 7
    lids: list = field(default_factory=list)

    def open_amount(self, frame):
        phase = (frame / 24.0 + self.seed * 0.37) % self.every
        k = phase * 24.0
        return 1.0 if k > self.length else abs(k / self.length * 2 - 1)


def breathe(frame, rate=0.3, depth=0.012):
    return 1 + depth * math.sin(frame / 24.0 * rate * 2 * math.pi)


def look_at(head, target, max_yaw=15, max_pitch=12):
    dx, dy, dz = (t - h for t, h in zip(target, head))
    yaw = math.degrees(math.atan2(dx, -dy))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    clamp = lambda v, m: max(-m, min(m, v))
    return clamp(yaw, max_yaw), clamp(pitch, max_pitch)


def say_hello(robot, frames=120):
    arm, ant = Spring(2.4, 0.35), Spring(4.0, 0.25)
    blink = Blink()
    for f in range(1, frames + 1):
        robot.arm_r = arm.step(wave_hand(f))
        robot.antenna = ant.step(robot.head_yaw * 0.6)
        robot.eyes = blink.open_amount(f)
        robot.chest = breathe(f)
        robot.key(f)
    return robot


if __name__ == "__main__":
    from kailli import Robot
    bot = say_hello(Robot("kailli"), frames=120)
    print("keys:", len(bot.keys), "-- coucou!")
'''

KW = set('import from as def class return if else elif for in while with lambda not and or is None True False '
         'try except pass yield field'.split())
TOK = re.compile(r'(#.*$)|("""[^"]*"""|"[^"]*"|\'[^\']*\')|(\b\d+(?:\.\d+)?\b)|([A-Za-z_]\w*)|(\s+)|(.)')
# display sRGB colours: navy-dark theme, cyan / orange / green / white only (post.py blooms pink, avoid it)
C_TXT, C_KW, C_FN, C_STR, C_NUM, C_COM, C_DEC, C_LN = ((0.88, 0.89, 0.92), (1.0, 0.62, 0.25), (0.38, 0.84, 1.0),
                                                       (0.62, 0.89, 0.48), (1.0, 0.82, 0.42), (0.45, 0.52, 0.68),
                                                       (0.98, 0.86, 0.45), (0.30, 0.35, 0.50))
TW, LH, FS, X0 = 1024, 32, 23, 66          # texture width, line height px, font size, code x start (after gutter)


def tokens(line):
    out = []; prev = ''
    for m in TOK.finditer(line):
        s = m.group(0)
        if m.group(1): c = C_COM
        elif m.group(2): c = C_STR
        elif m.group(3): c = C_NUM
        elif m.group(4):
            rest = line[m.end():]
            c = C_KW if s in KW else C_FN if (prev in ('def', 'class') or rest.startswith('(')) else C_TXT
            prev = s
        elif s == '@': c = C_DEC
        else: c = C_TXT
        out.append((s, c))
    return out


def make_code_texture(path):
    import blf, imbuf
    lines = CODE.split('\n')
    H = int(2 ** math.ceil(math.log2(len(lines) * LH + 8)))
    ib = imbuf.new((TW, H))
    fid = blf.load('C:/Windows/Fonts/consola.ttf') if os.path.exists('C:/Windows/Fonts/consola.ttf') else 0
    with blf.bind_imbuf(fid, ib, display_name='sRGB'):
        blf.size(fid, FS)
        cw = blf.dimensions(fid, 'MMMMMMMMMM')[0] / 10
        for i, ln in enumerate(lines):
            y = H - (i + 1) * LH + 9
            blf.color(fid, *C_LN, 1.0); s = str(i + 1); blf.position(fid, X0 - 16 - cw * len(s), y, 0); blf.draw_buffer(fid, s)
            col = 0
            for s, c in tokens(ln):
                if s.strip():
                    blf.color(fid, *c, 1.0); blf.position(fid, X0 + col * cw, y, 0); blf.draw_buffer(fid, s)
                col += len(s)
    ib.filepath = path; imbuf.write(ib)
    return lines, H, cw


# ------------------------------------------------------------------ small geometry helpers
def lathe(g, name, prof, mats, na=48):
    nP = len(prof)
    V = np.array([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, na, endpoint=False) for (r, z) in prof])
    F = np.array([(i * nP + j, ((i + 1) % na) * nP + j, ((i + 1) % na) * nP + j + 1, i * nP + j + 1)
                  for i in range(na) for j in range(nP - 1)])
    o = g['mesh_obj'](name, V, F, mats=mats); g['link_set'](o)
    return o


def box(g, name, size, loc, mat, parent=None, bevel=0.01, rot=(0, 0, 0)):
    bpy = g['bpy']
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = g['link_set'](bpy.context.active_object); o.name = name; o.scale = size
    o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'NONE'
        o.modifiers[-1].affect = 'EDGES'
    if parent is not None: o.parent = parent
    for p in o.data.polygons: p.use_smooth = True
    return o


def leaf_mesh(Ll, W, curl, fold, nu=12, nv=5):
    """lanceolate leaf on a short petiole, growing up then arching out along +X; V-fold along the midrib"""
    V, UV = [], []
    for i in range(nu + 1):
        u = i / nu
        a = curl * u ** 1.6                                     # arch angle along the length
        cx = Ll * (0.35 * u + 0.65 * u ** 2) * math.sin(min(a + 0.35, 1.6))
        cz = Ll * u * math.cos(min(a * 0.8, 1.4))
        b = np.clip((u - 0.22) / 0.78, 0, 1)
        w = max(W * math.sin(math.pi * b) ** 0.75 * (1 - 0.25 * b), 0.004)
        for j in range(nv + 1):
            v = j / nv * 2 - 1
            V.append((cx - abs(v) * w * fold * 0.3 * math.sin(a), v * w, cz + abs(v) * w * fold))
            UV.append((u, (v + 1) / 2))
    F = [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1)
         for i in range(nu) for j in range(nv)]
    return np.array(V), np.array(F), np.array([UV[k] for f in F for k in f])


# ------------------------------------------------------------------ build
def build(g):
    bpy, math_, Vector = g['bpy'], g['math'], g['Vector']
    clip, bake, new_mat, vinyl, rgb, link_set, tube = g['clip'], g['bake'], g['new_mat'], g['vinyl'], g['rgb'], g['link_set'], g['tube']
    ROOT = g['ROOT']; F = clip.f
    os.makedirs(ROOT + '/build/set', exist_ok=True)

    def empty(name, loc, rz=0.0):
        e = bpy.data.objects.new(name, None); g['EN'].objects.link(e); e.location = loc
        e.rotation_euler = (0, 0, math.radians(rz)); e.empty_display_size = 0.1
        return e

    # ================================================================ 1. monitor typing + scrolling code
    tex_path = ROOT + '/build/set/code.png'
    lines, TH, cw = make_code_texture(tex_path)
    nlines = len(lines)
    SW, SH, TABV = 0.80, 0.50, 0.93                         # screen size (m), tab bar starts at v=0.93
    VIS = (SH * TABV / SW * TW) / LH                        # visible code lines (same px density as width)

    # typing schedule, per baked frame: current line T, chars typed X (texture-u), scroll S (lines)
    rng = np.random.default_rng(11)
    T0 = g.get('CODE_T0', 15)                                                 # line being typed at the start of the shot
    t_line, t_x, t_s = [], [], []
    li, ch, wait, s = T0, 0.0, 0, max(0.0, T0 - (VIS - 3.5))
    for k in range(len(clip.bf)):
        L = len(lines[li]) if li < nlines else 0
        if wait > 0: wait -= 1
        elif ch < L: ch = min(L, ch + rng.uniform(2.5, 6.0))
        else:
            li = min(li + 1, nlines - 1); ch = 0.0
            wait = 0 if not lines[li].strip() else int(rng.choice([1, 1, 2, 2, 3, 7]))
        tgt = max(0.0, li - (VIS - 3.5))
        s += (tgt - s) * 0.3                                # smooth editor scroll
        t_line.append(li); t_x.append((X0 + ch * cw) / TW); t_s.append(s)
    blink = (np.mod(F, 14) < 8).astype(float)

    ms, t = new_mat('MonitorScreen')
    def val(name, arr):
        nd = t.n('ShaderNodeValue'); nd.name = name; nd.label = name
        nd.outputs[0].default_value = float(arr[0])
        return nd, arr
    nT, aT = val('T', np.array(t_line, float)); nX, aX = val('X', np.array(t_x)); nS, aS = val('S', np.array(t_s))
    nB, aB = val('Blink', blink)
    uv = t.n('ShaderNodeSeparateXYZ'); t.set(uv, 0, t.n('ShaderNodeTexCoord').outputs['UV'])
    u, v = uv.outputs[0], uv.outputs[1]
    Lc = t.math('ADD', nS.outputs[0], t.math('MULTIPLY', t.math('SUBTRACT', TABV, v), VIS / TABV))   # line coord from texture top
    tv = t.math('SUBTRACT', 1.0, t.math('MULTIPLY', Lc, LH / TH))
    vec = t.n('ShaderNodeCombineXYZ'); t.set(vec, 0, u); t.set(vec, 1, tv)
    im = t.n('ShaderNodeTexImage'); im.image = bpy.data.images.load(tex_path); im.extension = 'CLIP'; im.interpolation = 'Cubic'
    t.set(im, 'Vector', vec.outputs[0])
    lfl = t.math('FLOOR', Lc)
    cur = t.n('ShaderNodeMath'); cur.operation = 'COMPARE'; t.set(cur, 0, lfl); t.set(cur, 1, nT.outputs[0]); cur.inputs[2].default_value = 0.5
    before = t.math('LESS_THAN', lfl, t.math('SUBTRACT', nT.outputs[0], 0.5))
    typed = t.math('MULTIPLY', cur.outputs[0], t.math('LESS_THAN', u, nX.outputs[0]))
    shown = t.math('MULTIPLY', t.math('MAXIMUM', before, typed), t.math('LESS_THAN', v, TABV))
    shown = t.math('MAXIMUM', shown, t.math('MULTIPLY', t.math('LESS_THAN', u, X0 / TW * 0.9), t.math('LESS_THAN', v, TABV)))  # gutter numbers always on
    a_txt = t.math('MULTIPLY', im.outputs['Alpha'], shown)
    # cursor: thin bar right after the last typed char, blinking
    cx = t.math('SUBTRACT', u, nX.outputs[0])
    cursor = t.math('MULTIPLY', t.math('MULTIPLY', cur.outputs[0], t.math('MULTIPLY', t.math('GREATER_THAN', cx, 0.0), t.math('LESS_THAN', cx, 0.006))), nB.outputs[0])
    # IDE chrome: gutter, current-line highlight, tab bar with an orange tab marker
    bg = t.mix(t.math('LESS_THAN', u, X0 / TW * 0.82), rgb('121833'), rgb('0e1329'))
    bg = t.mix(t.math('MULTIPLY', cur.outputs[0], 0.6), bg, rgb('1d2547'))
    tab = t.math('GREATER_THAN', v, TABV)
    tabc = t.mix(t.math('LESS_THAN', u, 0.26), rgb('1a2142'), rgb('263063'))
    tabc = t.mix(t.math('MULTIPLY', t.math('LESS_THAN', u, 0.26), t.math('LESS_THAN', v, TABV + 0.008)), tabc, rgb('ff8a1f'))
    bg = t.mix(tab, bg, tabc)
    col = t.mix(a_txt, bg, im.outputs['Color'])
    col = t.mix(cursor, col, (0.95, 0.95, 0.95, 1))
    bs = t.n('ShaderNodeBsdfPrincipled'); t.set(bs, 'Base Color', (0.01, 0.012, 0.02, 1)); t.set(bs, 'Roughness', 0.22)
    t.set(bs, 'Emission Color', col); t.set(bs, 'Emission Strength', 3.0)
    t.link(bs, t.n('ShaderNodeOutputMaterial').inputs[0])
    for nd, arr in ((nT, aT), (nX, aX), (nS, aS), (nB, aB)):
        bake(ms.node_tree, f'nodes["{nd.name}"].outputs[0].default_value', clip.bf, arr)

    MON = empty('Monitor', (0.98, 1.38, 0.0), -14)
    shell = vinyl('MonitorShell', rgb('e2d8c3'), 0.5, 0.1)
    box(g, 'MonBezel', (0.88, 0.07, 0.58), (0, 0, 0.60), shell, MON, 0.025)
    box(g, 'MonBack', (0.62, 0.12, 0.40), (0, 0.07, 0.62), shell, MON, 0.05)
    box(g, 'MonNeck', (0.09, 0.05, 0.30), (0, 0.10, 0.24), shell, MON, 0.02)
    box(g, 'MonFoot', (0.34, 0.24, 0.03), (0, 0.06, 0.015), shell, MON, 0.012)
    hw, hh = SW / 2, SH / 2
    scr = g['mesh_obj']('MonScreen', [(-hw, -0.0365, 0.60 - hh), (hw, -0.0365, 0.60 - hh), (hw, -0.0365, 0.60 + hh), (-hw, -0.0365, 0.60 + hh)],
                        [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False, mats=[ms])
    link_set(scr); scr.parent = MON
    # power led (soft green) and sticky notes on the bezel
    led, tl_ = new_mat('MonLed'); e = tl_.n('ShaderNodeEmission'); tl_.set(e, 'Color', rgb('7dff9a')); tl_.set(e, 'Strength', 4.0)
    tl_.link(e, tl_.n('ShaderNodeOutputMaterial').inputs[0])
    box(g, 'MonLedDot', (0.018, 0.006, 0.008), (0.37, -0.036, 0.33), led, MON, 0)
    for nm, c, loc, rz in (('NoteY', 'f6d56a', (-0.40, -0.04, 0.83), 9), ('NoteM', 'a9dcc4', (0.43, -0.04, 0.78), -7)):
        n_ = box(g, nm, (0.11, 0.004, 0.11), loc, vinyl(nm, rgb(c), 0.8, 0, 0, clay=False), MON, 0.002, (0, math.radians(rz), 0))
        n_.modifiers.new('bend', 'SIMPLE_DEFORM').deform_method = 'BEND'; n_.modifiers[-1].angle = math.radians(-18)
        n_.modifiers[-1].deform_axis = 'X'

    # ================================================================ 2. potted plant (terracotta) with swaying leaves
    PL = empty('Plant', (-0.93, 1.12, 0.0)); PL.scale = (1.3, 1.3, 1.3)
    terra, tt = new_mat('Terracotta')
    tc = tt.n('ShaderNodeTexCoord').outputs['Object']
    nz = tt.noise(tc, 30, 3, 0.6).outputs[0]
    pb = tt.n('ShaderNodeBsdfPrincipled'); tt.set(pb, 'Base Color', tt.ramp(nz, [(0.3, rgb('9c4a2a')), (0.7, rgb('c0673e'))]))
    tt.set(pb, 'Roughness', 0.85); tt.set(pb, 'Sheen Weight', 0.25)
    bm = tt.n('ShaderNodeBump'); tt.set(bm, 'Height', tt.noise(tc, 180, 3, 0.6).outputs[0]); bm.inputs['Distance'].default_value = 0.002
    tt.set(pb, 'Normal', bm.outputs[0]); tt.link(pb, tt.n('ShaderNodeOutputMaterial').inputs[0])
    pot = lathe(g, 'Pot', [(0.0, 0.0), (0.105, 0.0), (0.112, 0.01), (0.135, 0.20), (0.152, 0.205), (0.158, 0.25), (0.15, 0.262),
                           (0.138, 0.258), (0.13, 0.21), (0.0, 0.215)], [terra])
    pot.modifiers.new('s', 'SUBSURF').render_levels = 1; pot.parent = PL
    soil = vinyl('Soil', rgb('3a2618'), 0.95, 0, 0, clay=False)
    sl = lathe(g, 'Soil', [(0.0, 0.232), (0.12, 0.226), (0.131, 0.22)], [soil], 32); sl.parent = PL
    leafm = vinyl('Leaf', rgb('4f8a3e'), 0.55, 0.3)
    leafm2 = vinyl('LeafLight', rgb('6aa24c'), 0.55, 0.3)
    rl = np.random.default_rng(5)
    NL = 11
    for k in range(NL):
        az = 360.0 * k / NL + rl.uniform(-14, 14)
        Ll = rl.uniform(0.30, 0.46); W = rl.uniform(0.045, 0.065)
        if math.cos(math.radians(az)) > 0.3: Ll *= 0.62           # keep leaves pointing at the robot short (no clutter by the head)
        V, Fq, UV = leaf_mesh(Ll, W, rl.uniform(0.9, 1.6), rl.uniform(0.25, 0.45))
        lf = g['mesh_obj'](f'Leaf{k}', V, Fq, UV, mats=[leafm if k % 3 else leafm2]); link_set(lf)
        lf.modifiers.new('s', 'SUBSURF').render_levels = 1
        sol = lf.modifiers.new('t', 'SOLIDIFY'); sol.thickness = 0.003
        lf.parent = PL; lf.location = (0.02 * math.cos(math.radians(az)), 0.02 * math.sin(math.radians(az)), 0.225)
        tilt = math.radians(rl.uniform(-4, 10))
        # sway: slow drift around the base, each leaf its own phase; outer leaves move more
        sw = clip.drift(math.radians(2.6), rl.uniform(0.35, 0.6), seed=100 + k)
        tw = clip.drift(math.radians(2.0), rl.uniform(0.4, 0.7), seed=200 + k)
        rot = np.stack([0 * F + sw * 0.5, tilt + sw, math.radians(az) + tw], -1)
        lf.rotation_mode = 'XYZ'
        bake(lf, 'rotation_euler', clip.bf, rot)

    # ================================================================ 3. desk lamp washing the wall (back left)
    LA = empty('Lamp', (-1.28, 1.9, 0.0), 0)
    sage = vinyl('LampSage', rgb('86a596'), 0.45, 0.05)
    metal, tm = new_mat('LampMetal')
    bmm = tm.n('ShaderNodeBsdfPrincipled'); tm.set(bmm, 'Base Color', rgb('c9b48c')); tm.set(bmm, 'Metallic', 1.0); tm.set(bmm, 'Roughness', 0.35)
    tm.link(bmm, tm.n('ShaderNodeOutputMaterial').inputs[0])
    base = lathe(g, 'LampBase', [(0, 0), (0.13, 0), (0.14, 0.012), (0.13, 0.035), (0.05, 0.05), (0.0, 0.052)], [sage]); base.parent = LA
    base.modifiers.new('s', 'SUBSURF').render_levels = 1
    P0, P1, P2 = Vector((0, 0, 0.05)), Vector((-0.08, 0.05, 0.62)), Vector((0.26, -0.04, 0.92))
    for nm, a, b in (('LampArm1', P0, P1), ('LampArm2', P1, P2)):
        o = tube(nm, [a, b], 0.013, metal, None); link_set(o); o.parent = LA
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=P1, segments=16, ring_count=8)
    j = link_set(bpy.context.active_object); j.data.materials.append(sage); j.parent = LA
    shade = lathe(g, 'LampShade', [(0.0, 0.0), (0.03, 0.0), (0.045, -0.04), (0.075, -0.12), (0.11, -0.19), (0.104, -0.195),
                                   (0.07, -0.125), (0.04, -0.045), (0.0, -0.035)], [sage])
    shade.modifiers.new('s', 'SUBSURF').render_levels = 1
    shade.parent = LA; shade.location = P2
    aim = Vector((0.25, 0.55, -0.45)).normalized()          # toward the wall/desk behind: bulb never faces the camera
    shade.rotation_euler = (-aim).to_track_quat('Z', 'Y').to_euler()
    spd = bpy.data.lights.new('LampSpot', 'SPOT'); spd.energy = 42; spd.color = rgb('ffb25e')[:3]
    spd.spot_size = math.radians(95); spd.spot_blend = 0.7; spd.shadow_soft_size = 0.05
    so = bpy.data.objects.new('LampSpot', spd); g['EN'].objects.link(so); so.parent = LA
    so.location = P2 + aim * 0.06; so.rotation_euler = aim.to_track_quat('-Z', 'Y').to_euler()
    so.visible_camera = False

    # ================================================================ 4. pencil cup (right, behind the paper stack)
    PC = empty('PencilCup', (0.92, 0.86, 0.0), 0)
    mustard = vinyl('CupMustard', rgb('e0a84a'), 0.5, 0.05)
    cup = lathe(g, 'Cup', [(0, 0), (0.075, 0), (0.08, 0.01), (0.08, 0.20), (0.072, 0.205), (0.07, 0.2), (0.07, 0.02), (0, 0.02)], [mustard], 40)
    cup.modifiers.new('s', 'SUBSURF').render_levels = 1; cup.parent = PC
    for k, (c, tilt, az, ln) in enumerate((('3b6fd0', 9, 30, 0.34), ('f27a08', 13, 160, 0.31), ('2f9e7a', 7, 260, 0.36), ('ece4cf', 11, 330, 0.30))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.011, depth=ln, location=(0, 0, 0))
        pc_ = link_set(bpy.context.active_object); pc_.data.materials.append(vinyl(f'Pencil{k}', rgb(c), 0.5, 0, 0, clay=False))
        pc_.parent = PC; a = math.radians(az)
        pc_.rotation_euler = (math.radians(tilt) * math.cos(a), math.radians(tilt) * math.sin(a), 0)
        d = Vector((0, 0, ln / 2)); d.rotate(pc_.rotation_euler)
        pc_.location = Vector((0.03 * math.cos(a + 3.1), 0.03 * math.sin(a + 3.1), 0.025)) + d
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.011, depth=0.03, location=(0, 0, ln / 2 + 0.015))
        tip = link_set(bpy.context.active_object); tip.data.materials.append(vinyl('PencilWood', rgb('e8c9a0'), 0.7, 0, 0, clay=False))
        tip.parent = pc_

    # ================================================================ 5. cable from monitor to the lamp corner (back of desk)
    cab = vinyl('Cable', rgb('2a2d3a'), 0.6, 0, 0, clay=False)
    pts = [Vector(p) for p in ((1.02, 1.50, 0.35), (1.06, 1.56, 0.10), (0.95, 1.72, 0.008), (0.5, 1.95, 0.008),
                               (0.0, 2.05, 0.008), (-0.7, 2.12, 0.008), (-1.28, 1.95, 0.012))]
    seg = []
    for a, b in zip(pts[:-1], pts[1:]):
        for s_ in np.linspace(0, 1, 5, endpoint=False): seg.append(a.lerp(b, s_))
    seg.append(pts[-1])
    o = tube('Cable', seg, 0.008, cab, None); link_set(o)
    print('SET DRESSING ok: code lines', nlines, 'visible', round(VIS, 1))
