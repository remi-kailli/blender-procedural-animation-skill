"""Starting head module: works as it is, a plain egg with neutral demo values. Replace every number from your own sheets.
Copy it next to the scripts of the skill (face_kit.py, face_render.py, face_sheets.py, face_pass.py).
Render: blender -b --factory-startup --python-exit-code 3 --python face_render.py -- face_module.py forms color closeup
Sheets: python face_sheets.py face_module.py forms color closeup      (needs REF)"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'kit'), os.path.join(HERE, '..', 'scripts')]
from face_kit import *

OUT = os.path.join(HERE, 'out_head')


def oval(w, top, bottom, n=11):
    """DEMO outline from the top to the bottom. Replace it by 8 to 15 points (distance, z) read with sheet_profile.py."""
    m, h = (top + bottom) / 2, (top - bottom) / 2
    return [(w * math.sin(t), m + h * math.cos(t)) for t in np.linspace(0, math.pi, n)]


# ---------------------------------------------------------------- 1. skull: front (half width, z), side fore (forward, z), side back (backward, z)
SKULL = Surface(oval(.270, .50, 0), oval(.250, .50, 0), oval(.260, .50, 0), (0, 0, .25), name='skull')

# ---------------------------------------------------------------- 2. features; {} = demo values of the kit
FACE = Face(SKULL, eye={}, mouth={}, brow={},
            mounds=[dict(at=(.150, .170), w=.30, key='cheek'), dict(at=(0, .060), w=.34, key='chin', mirror=False)],
            base={})                                           # settings specific to the character, e.g. {'jaw': 0., 'lu': 10.}

# ---------------------------------------------------------------- 3. expressions, in the order of the sheet (the first is the neutral one)
# DEMO values: they only show which settings work together. Fit each one next to its sheet.
EXPR = {
    'neutral': dict(),
    'joy': dict(hw=.070, cu=.015, up=.008, dn=.060, mz=.008, cheek=.012, chin=.005, ld=-50, bz=.010),
    'laugh': dict(hw=.075, cu=.015, up=.008, dn=.075, mz=.008, cheek=.015, chin=.005, lu=40, ld=40, bz=.012),
    'surprise': dict(hw=.035, cu=0, up=.035, dn=.055, chin=.008, lu=70, bz=.025, pup=.85, tong=.7),
    'worried': dict(hw=.040, cu=-.012, up=.018, dn=.014, bz=.008, ba=-25, bc=-.4, ls=-10, lu=52, tong=.7),
    'sad': dict(hw=.042, cu=-.020, mz=-.006, bz=-.008, ba=-28, bc=-.4, ls=-22, lu=38, gz=-10),
    'thoughtful': dict(hw=.032, cu=-.006, mx=.030, wave=.004, gx=15, gz=15, luL=-15, luR=8, bzL=-.015, bzR=.030, baL=12, bc=.7),
    'determined': dict(hw=.045, cu=.014, bz=-.025, ba=25, bc=.2, ls=18, lu=42, ld=-65),
}

# ---------------------------------------------------------------- 4. matte colors and framings. DEMO colors: read yours on the sheet
PALETTE = dict(skin=dict(color='#c8b8a8', tint='#d89080'), mouth='#6a2028', tongue='#d06a70', eye='#fafafa', pupil='#141414', glint='#ffffff',
               lashes='#2a2624', brow='#5a5048')
EYES = dict(eye=.82, pupil=.008, glint=.9, lashes=.02, brow=.10, mouth=.03, tongue=.30)            # kept in black and white in the grey renders
FRAME = dict(scale=1.0, z=.25)
VIEWS = [('front', 0), ('three_quarter', 45), ('side', 90)]    # 90: the face looks right; -90: left. Follow the sheet.
CLOSEUP = dict(scale=.45, x=-.10, z=.20, expr=['neutral', 'joy', 'laugh', 'determined'])
REF = dict(grey='grey_sheet.png', px=1000., ground=650, cx=dict(front=500, three_quarter=1200, side=1900), expressions=None)


def ear(e):
    """example of an attached part: root behind the outline (y > 0)"""
    return ball(A([.225, .070, .360]), (.050, .030, .055))


def checks():
    print(f'CHECK ear: {SKULL.free_outline(ear(1)[0])} points in front of the outline (expected 0)')


def head(expr, mats, parent):
    P = FACE.params(EXPR[expr] if isinstance(expr, str) else expr)
    v, f, i = FACE.skin(P)
    O = [mesh('skin', (v, f), [mats['skin'], mats['mouth']], parent, i, dict(blush=FACE.blush(v, (.170, .140), .40)))]
    t = FACE.tongue(P)
    if t:
        O.append(mesh('tongue', t, mats['tongue'], parent))
    clay = mats['pupil'] is mats['skin']                       # clay: bare eyeball
    for e, sd in ((1, 'R'), (-1, 'L')):
        for n, vf in FACE.eye_parts(P, e).items():
            if not (clay and n in ('pupil', 'glint')):
                O.append(mesh(f'{n}_{sd}', vf, mats[n], parent))
        O.append(mesh(f'brow_{sd}', FACE.brow(P, e), mats['brow'], parent))
        O.append(mesh(f'ear_{sd}', ear(1) if e > 0 else mirror(ear(1)), mats['skin'], parent))
    return O
