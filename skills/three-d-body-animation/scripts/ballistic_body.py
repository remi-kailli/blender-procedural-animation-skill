"""Weight of an animated body: gravity at the scale of the scene, one throw between two poses, soft parts, probe. Pure numpy.

Use as a module (from ballistic_body import *), or  python ballistic_body.py  for a self-test, or
  python ballistic_body.py probe com.csv --air 21-31 [--fps 24 --size-units UNITS --size-m METRES]
com.csv: one line per frame, `x,z` or `x,y,z` of the centre of gravity (last column = up), a single jump per file.
--air: first and last airborne line, counted from 0. --size-units, --size-m: one length known in the scene and in reality.
Exit code 1 when gravity is not constant or the top is not inside the flight. A drop without a push has no top: read its gravity only.
"""
import sys
import numpy as np


def gravity(size_units, size_m, fps):
    """9.81 m/s2 in scene units per frame2, from one length known in both (height at the back, body length)."""
    return 9.81 * size_units / size_m / fps ** 2


def com(parts):
    """parts: iterable of (mass share, point). Shares need not add up to one."""
    m = np.array([p[0] for p in parts], float)
    return (m[:, None] * np.array([p[1] for p in parts], float)).sum(0) / m.sum()


class Throw:
    """The only path a body can follow in the air: C0 at frame f0, C1 at frame f1, gravity g on the last axis."""

    def __init__(s, C0, C1, f0, f1, g):
        s.C0, s.C1, s.f0, s.T, s.g = np.array(C0, float), np.array(C1, float), f0, f1 - f0, g
        s.v0 = (s.C1 - s.C0) / s.T
        s.v0[-1] += g * s.T / 2
        s.v1 = s.v0.copy()
        s.v1[-1] -= g * s.T
        s.apex = f0 + s.v0[-1] / g                      # after f1: the body is still rising at contact, it will look weightless
        s.rise = s.v0[-1] ** 2 / (2 * g)

    def __call__(s, f):
        u = f - s.f0
        p = s.C0 + s.v0 * u
        p[-1] -= s.g * u * u / 2
        return p


def push(C0, C1, v1, f0, f1, f):
    """Height from rest to the speed of the throw: slow, then faster and faster. Returns a scalar (use it on the up axis)."""
    T, d = f1 - f0, C1 - C0
    n = v1 * T / d                                       # n < 2: not enough frames or too much speed, start the push later or lower
    return C0 + d * max(0.0, (f - f0) / T) ** n


def hermite(u, h, y0, m0, y1, m1):
    """Joins two states with their speeds (landing: from the speed of the throw to the lowest point at speed 0)."""
    return (2*u**3 - 3*u*u + 1)*y0 + (u**3 - 2*u*u + u)*h*m0 + (3*u*u - 2*u**3)*y1 + (u**3 - u*u)*h*m1


def soft_chain(target, base_acc, stiff, gain, damp=.62, h=.25):
    """Tail, ears, rope: absolute link angles (radians) that follow `target` [n, links] late and react to the acceleration
    `base_acc` [n, 2] (forward, up) of what carries them. h = time step in frames. Returns the angles [n, links]."""
    k, g = np.asarray(stiff, float), np.asarray(gain, float)
    th, w, out = target[0].copy(), np.zeros(target.shape[1]), np.zeros_like(target)
    for i in range(len(target)):
        out[i] = th
        F = -base_acc[i]
        w += h * (k * (target[i] - th) - 2 * damp * np.sqrt(k) * w + g * (np.cos(th) * F[1] - np.sin(th) * F[0]))
        th = th + h * w
    return out


def probe(C, air, g_ref=None):
    """C [frames, axes], air = (first, last) frame index in the air (0-based). Prints and returns the measured gravity."""
    a = np.diff(C, 2, axis=0)[air[0]:air[1] - 1]
    up, side = -a[:, -1], np.abs(a[:, :-1]).max()
    m = up.mean()
    spread = (up.max() - up.min()) / max(abs(m), 1e-9)
    apex = int(np.argmax(C[:, -1]))
    ok = m > 0 and spread < .5 and air[0] < apex < air[1]
    print(f'gravity measured {m:.3f} (min {up.min():.3f}, max {up.max():.3f}), sideways acceleration max {side:.3f}, top at frame index {apex}')
    if g_ref:
        print(f'real gravity at this scale {g_ref:.3f}: ratio {m / g_ref:.2f} (under about 0.5 the body floats, unless slow motion is wanted)')
    print('PASS' if ok else 'REVISE: gravity not constant, or no top inside the flight')
    return m, ok


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        sys.exit(print(__doc__))
    if len(sys.argv) > 2 and sys.argv[1] == 'probe':
        opt = dict(zip(sys.argv[3::2], sys.argv[4::2]))
        C = np.loadtxt(sys.argv[2], delimiter=',', ndmin=2)
        a, b = (int(x) for x in opt['--air'].split('-'))
        gr = gravity(float(opt['--size-units']), float(opt['--size-m']), float(opt.get('--fps', 24))) if '--size-m' in opt else None
        sys.exit(0 if probe(C, (a, b), gr)[1] else 1)
    t = Throw((0, 1.), (4., 2.), 10, 22, .05)
    C = np.array([t(f) for f in range(10, 23)])
    assert np.allclose(C[-1], (4., 2.)) and probe(C, (0, 12), gravity(3., 1., 24))[1]
    flat = np.stack([np.linspace(0, 4, 11), 1 + 1. * np.sin(np.linspace(0, np.pi / 2, 11))], 1)
    assert not probe(flat, (0, 10))[1], 'a body that stops rising exactly at contact must be refused'
    assert abs(push(1., 3., .9, 13, 21, 21) - 3.) < 1e-9
    A = soft_chain(np.zeros((200, 3)), np.tile([0., .1], (200, 1)), (.6, .4, .2), (.1, .3, .6))
    assert (A[-1] < 0).all(), 'pushed up, a horizontal tail lags down'
    print('self-test ok')
