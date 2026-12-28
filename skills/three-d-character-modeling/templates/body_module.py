"""Starting body module: a neutral figure in a T-shirt, bare legs, demo values. Works as it is; replace every number from your own sheets.
In the same folder: face_kit.py, face_render.py, face_sheets.py, face_pass.py (skill three-d-face-modeling) and body_kit.py.
Render: blender -b --factory-startup --python-exit-code 3 --python face_render.py -- body_module.py forms color closeup
Sheets: python face_sheets.py body_module.py forms color closeup      (needs REF)
Frame: ground z = 0, face towards -y, z up; same unit as the head (head about 0.5 high)."""
import functools, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'kit')]
from body_kit import *

OUT = os.path.join(HERE, 'out_body')
NECK_Z = .500                                                  # height where the base of the head sits, read on the full sheet


def oval(w, top, bottom, n=13):
    """DEMO outline from the top to the bottom. Replace it by 10 to 13 points (distance, z) read with sheet_profile.py."""
    m, h = (top + bottom) / 2, (top - bottom) / 2
    return [(w * math.sin(t), m + h * math.cos(t)) for t in np.linspace(0, math.pi, n)]


# ---------------------------------------------------------------- 1. torso: outlines without arms, head or clothing
TORSO = Body(oval(.170, .550, .120), oval(.140, .550, .120), oval(.135, .550, .120), (0, 0, .335), deg=8, name='torso')
NECK_R = .080                                                  # radius of the neckline
TH = .012                                                      # thickness of the fabric
SHIRT = thicker(TORSO, TH)

# ---------------------------------------------------------------- 2. poses: height and forward angle of the arm (degrees), stretch; L / R = left / right of the screen
REST = dict(up=-30., fwd=5., reach=1.)
EXPR = {
    'neutral': dict(),
    'raised': dict(L=dict(up=20, fwd=20), R=dict(up=20, fwd=20)),
    'down': dict(L=dict(up=-50, fwd=10), R=dict(up=-50, fwd=10)),
    'forward': dict(L=dict(up=-10, fwd=40), R=dict(up=-10, fwd=40)),
}


def once(f):
    """keeps a part already computed for the same pose: the sheets ask for the same one several times"""
    memo = {}

    @functools.wraps(f)
    def g(q=None):
        k = tuple(sorted(dict(REST, **(q or {})).items()))
        if k not in memo:
            memo[k] = f(q or {}) if f.__code__.co_argcount else f()
        return memo[k]
    return g


def arm_axis(q, n=90):
    """axis of the arm on the right of the screen: root FIXED at the core of the torso, then shoulder, then hand"""
    q = dict(REST, **q)
    a, f = rad(q['up']), rad(q['fwd'])
    d = A([math.cos(a) * math.cos(f), -math.cos(a) * math.sin(f), math.sin(a)])
    I, S = A([.040, 0, .410]), A([.110, 0, .450])
    u, t = np.linspace(0, 1, 32)[:-1, None], np.linspace(0, 1, n)[:, None]
    m = d * np.linalg.norm(S - I)
    root = (2 * u**3 - 3 * u**2 + 1) * I + (u**3 - 2 * u**2 + u) * (S - I) + (3 * u**2 - 2 * u**3) * S + (u**3 - u**2) * m
    return np.concatenate([root, S + d * .190 * q['reach'] * t]), np.concatenate([np.zeros(31), t[:, 0]])


@once
def arm(q):
    """arm and simplified hand in a single volume"""
    C, s = arm_axis(q)
    vf, F = limb(TORSO, C, .0450 + .0060 * smooth(.45, 1, s), k=.055)
    return vf, F, axis_param(C)(vf[0])


@once
def sleeve(q):
    """sleeve: the same limb, thicker, merged into the T-shirt and cut before the elbow"""
    C, s = arm_axis(q)
    n = 31 + int(.55 * 90)
    return limb(SHIRT, C[:n], .0600 + .004 * smooth(.2, .55, s[:n]), k=.05, lip=.0055, reach=.05, sink=.00003, dive=.0015)      # visible joint: ridge removed


@once
def leg():
    """bare thigh merged into the belly; the foot comes over it"""
    C = spline([(.045, 0, .300), (.075, 0, .200), (.085, 0, .130), (.085, 0, .085)], 120)      # the round end stays hidden in the foot
    return limb(TORSO, C, .0680, k=.05, reach=.04, sink=.00003, dive=.0015)


@once
def foot():
    return boot(.085, .066, .0660, .0660, .0660, flare=(.010, .040, .010), r=.024, bulge=.060)


@once
def shirt():
    return garment(TORSO, TH, None, neck=NECK_R, bottom=lambda q: .215 + 0 * q)


@once
def collar():
    p, N = ring_at(SHIRT, NECK_R + .004)
    return loop_on(p - N * .003, N, .0090, .0080)


@once
def neck():
    return tube([(0, 0, .50), (0, 0, .53), (0, 0, .550)], [.064, .062, .060], up=[0, 1., 0], k=96)


# ---------------------------------------------------------------- 3. colors, framings. DEMO colors: read yours on the sheet
SKIN, HAND = '#c8b8a8', '#8a8078'
PALETTE = dict(skin=SKIN, arm='Col', foot=HAND, fabric='#7f93a8')
EYES = {}
FRAME = dict(scale=1.0, z=.30)
VIEWS = [('front', 0), ('side', 90), ('back', 180)]
CLOSEUP = dict(scale=.50, x=-.12, z=.36, expr=['neutral', 'raised'])
REF = dict(grey='body_sheet.png', px=900., ground=650, cx=dict(front=450, side=1150, back=1850), expressions=None)


def checks():
    for n, q in EXPR.items():
        for sd in 'LR':
            r = q.get(sd, {})
            C, _ = arm_axis(r)
            out = int((np.diff((TORSO.outside(C) > 0).astype(int)) != 0).sum())
            print(f'CHECK {n} {sd}: arm {arm(r)[1].open:.4f}, sleeve {sleeve(r)[1].open:.4f} (expected < .001); axis leaves {out} time(s) (expected 1)')
    print(f'CHECK leg: {leg()[1].open:.4f} (expected < .001)')


def head(pose, mats, parent):
    """name imposed by face_render.py; here it builds the body"""
    q = EXPR[pose] if isinstance(pose, str) else pose
    O = [mesh('torso', ball_on(TORSO), mats['skin'], parent), mesh('neck', neck(), mats['skin'], parent),
         mesh('shirt', shirt(), mats['fabric'], parent), mesh('collar', collar(), mats['fabric'], parent)]
    for e, sd in ((1, 'R'), (-1, 'L')):
        m = (lambda vf: vf) if e > 0 else mirror
        vf, _, s = arm(q.get(sd, {}))
        O += [mesh('arm_' + sd, m(vf), mats['arm'], parent, col=paint(smooth(.735, .750, s), SKIN, HAND)),
              mesh('sleeve_' + sd, m(sleeve(q.get(sd, {}))[0]), mats['fabric'], parent),
              mesh('leg_' + sd, m(leg()[0]), mats['skin'], parent), mesh('foot_' + sd, m(foot()), mats['foot'], parent)]
    return O
