"""Frame orders for an intended shake (see references/shaking-and-vibration.md). Python standard library only, no 3D software needed.

  python shake_order.py step-back 9               two positions forward, one back: 1 3 2 4 3 5 ... 9 ; 2n - 4 frames
  python shake_order.py settling 17               extreme to extreme, closer to rest each time: 1 17 2 16 ... 9 ; n frames, n odd
  python shake_order.py two-path 12 [--end 0.1]   two alternating paths, apart in the middle, close at both ends ; 2n frames
  add --range 10 40 to print, for each output frame, the time at which the action animated from 10 to 40 is evaluated
  add --json for a machine-readable list

Output, one entry per frame:
  step-back, settling : the position (1..n) of the action to show
  two-path            : progress/offset. Progress 0..1 along the action; offset -1..1, to multiply by the chosen amplitude
                        and add to ONE part of the body, across its path
Settling expects an action that goes from one extreme (position 1) to the other (position n) with rest in the middle."""
import argparse
import json
import math


def step_back(n=9):
    """Two positions forward, one back; 2n - 4 frames."""
    if n < 3:
        raise ValueError('step-back needs at least 3 positions')
    return [x for i in range(1, n - 1) for x in (i, i + 2)]


def settling(n=17):
    """From one extreme to the other, closing in on rest in the middle; n frames, n odd."""
    if n < 3 or n % 2 == 0:
        raise ValueError('settling needs an odd number of positions, at least 3')
    m = (n + 1) // 2
    return [x for i in range(1, m) for x in (i, n + 1 - i)] + [m]


def two_path(n=12, end=.1):
    """Two alternating paths, apart in the middle; end = share of the offset left at both ends; 2n frames."""
    if n < 2:
        raise ValueError('two-path needs at least 2 positions')
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = end + (1 - end) * math.sin(math.pi * u)
        out += [(u, a), (u, -a)]
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('recipe', choices=('step-back', 'settling', 'two-path'))
    p.add_argument('positions', type=int, nargs='?', help='number of positions n (default 9, 17 or 12)')
    p.add_argument('--end', type=float, default=.1, help='two-path: share of the offset left at both ends, 0 to 1')
    p.add_argument('--range', type=float, nargs=2, metavar=('A', 'B'), help='frames between which the action is already animated')
    p.add_argument('--json', action='store_true')
    a = p.parse_args(argv)
    if not 0 <= a.end <= 1:
        p.error('--end must be between 0 and 1')
    default = {'step-back': 9, 'settling': 17, 'two-path': 12}
    n = default[a.recipe] if a.positions is None else a.positions
    try:
        order = two_path(n, a.end) if a.recipe == 'two-path' else {'step-back': step_back, 'settling': settling}[a.recipe](n)
    except ValueError as e:
        p.error(str(e))
    rows = []
    for x in order:
        u = x[0] if a.recipe == 'two-path' else (x - 1) / (n - 1)
        r = {'progress': round(u, 4), 'offset': round(x[1], 4)} if a.recipe == 'two-path' else {'position': x}
        if a.range:
            r['time'] = round(a.range[0] + u * (a.range[1] - a.range[0]), 3)
        rows.append(r)
    if a.json:
        print(json.dumps(rows))
        return
    show = lambda r: (str(r['position']) if 'position' in r else f"{r['progress']:.2f}/{r['offset']:+.2f}") + (f"@{r['time']:g}" if 'time' in r else '')
    print(len(rows), 'frames:', *map(show, rows))


if __name__ == '__main__':
    main()
