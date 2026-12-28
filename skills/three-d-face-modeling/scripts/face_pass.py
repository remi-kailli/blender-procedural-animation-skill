"""One complete check pass: forms on the CPU, images under the GPU lock, sheets, comparison with the previous pass.
python face_pass.py MODULE.py mode [mode ...] --lock LOCKFILE --role NAME [--wait 3600] [--timeout 900] [--max 4] [--extend "reason"] [--blender PATH] [--gpu-lock PATH]
modes: those of face_render.py. Needs numpy, pillow and scipy (sheets). Blender: --blender, variable BLENDER, or command `blender`.

Stops at the first failing step: never a sheet made of old images.
Keeps a numbered copy of the sheets in OUT/passes and says what changed since the previous pass.
Beyond --max passes, refuses: deliver with the remaining defects written down, or run again with --extend "reason" (reviewer feedback, blocking defect), which opens a new series.
Stages: reads the stages.json of the project (stage_gate.py, skill three-d-modeling) and refuses when the stage of the requested mode may not start.
Modes expressions, closeup and a single expression: stage `expressions`; other modes: stage `form`. Other name: --stage NAME. Trial without a plan: --no-stages "reason", printed.
Codes: 5 stage refused, 75 GPU busy, 3 limit reached, 4 stale images, otherwise the code of the failing step."""
import argparse, json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SHOW = re.compile(r'RENDER|FORM|CHECK|coefficients|ARTICULATED|READY|Error|error|line |unknown|assert|QUEUED|LOCK|BUSY|TIMEOUT|STALE')
SEEN, LOCAL = 1., 10.                                          # starting points: % of the image, % of the most changed 64-pixel tile


def find_lock(given):
    for p in (given, os.path.join(HERE, 'gpu_lock.py'), os.path.join(HERE, '..', '..', 'procedural-blender-animation', 'scripts', 'gpu_lock.py')):
        if p and os.path.isfile(p):
            return os.path.abspath(p)
    sys.exit('gpu_lock.py not found: give --gpu-lock')


def stages_ok(module, modes, name, why):
    """the missing sheet stops the pass here, not in a report"""
    if why:
        print(f'NO STAGE PLAN: {why}. Technical trial only: say so when showing it.')
        return True
    p = next((x for x in (HERE, os.path.join(HERE, '..', '..', 'three-d-modeling', 'scripts')) if os.path.isfile(os.path.join(x, 'stage_gate.py'))), None)
    if not p:
        print('stage_gate.py not found: copy it next to this script')
        return False
    sys.path.insert(0, p)
    import stage_gate as G
    try:
        g = G.Gate(G.find(os.path.dirname(module)))
        for s in [name] if name else sorted({'expressions' if m in ('expressions', 'closeup') or m not in ('forms', 'bands', 'color') else 'form' for m in modes}):
            g.check(s)
        return True
    except G.Refused as x:
        print(x)
        return False


def step(name, cmd, log):
    t, tail = time.time(), []
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    with open(log, 'a', encoding='utf-8') as f:
        for x in p.stdout:
            f.write(x)
            tail = (tail + [x.rstrip()])[-15:]
            if SHOW.search(x):
                print(x.rstrip(), flush=True)
    code = p.wait()
    print(f'STEP {name}: {time.time() - t:.0f}s' + (f', FAILED code {code}. Log: {log}' if code else ''), flush=True)
    if code:
        print('\n'.join('  | ' + x for x in tail))
    return code


def change(a, b):
    """share of clearly different pixels: whole image, then the most changed tile"""
    import numpy as np
    from PIL import Image
    x, y = (np.asarray(Image.open(p).convert('RGB')).astype(int) for p in (a, b))
    if x.shape != y.shape:
        return None
    d = np.abs(x - y).max(-1) > 12
    h, w = (q // 64 * 64 for q in d.shape)
    return 100 * d.mean(), 100 * d[:h, :w].reshape(h // 64, 64, w // 64, 64).mean((1, 3)).max()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('module')
    p.add_argument('modes', nargs='+')
    p.add_argument('--lock', required=True)
    p.add_argument('--role', default='pass')
    p.add_argument('--wait', type=int, default=3600)
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('--max', type=int, default=4)
    p.add_argument('--extend')
    p.add_argument('--blender', default=os.environ.get('BLENDER') or shutil.which('blender'))
    p.add_argument('--gpu-lock')
    p.add_argument('--stage')
    p.add_argument('--no-stages')
    a = p.parse_args()
    if not stages_ok(os.path.abspath(a.module), a.modes, a.stage, a.no_stages):
        return 5
    if not a.blender:
        sys.exit('Blender not found: give --blender')
    lock, module = find_lock(a.gpu_lock), os.path.abspath(a.module)
    q = subprocess.run([sys.executable, '-c', 'import importlib.util as u, os, sys; sys.path[:0] = sys.argv[2:]; s = u.spec_from_file_location("m", sys.argv[1]); m = u.module_from_spec(s); s.loader.exec_module(m); print("OUT=" + os.path.abspath(m.OUT))',
                        module, HERE, os.path.dirname(module)], capture_output=True, text=True)
    if q.returncode:
        sys.exit('the module does not load:\n' + q.stderr[-1500:])
    out = q.stdout.split('OUT=')[-1].strip()
    keep = os.path.join(out, 'passes')
    os.makedirs(keep, exist_ok=True)
    book = os.path.join(keep, 'passes.json')
    try:
        B = json.load(open(book, encoding='utf-8'))
    except (OSError, ValueError):
        B = dict(passes=[], start=0)
    if a.extend:
        B['start'] = len(B['passes'])
    done = len(B['passes']) - B['start']
    if done >= a.max:
        print(f'LIMIT: {done} passes already made in this folder. Deliver the last one with the remaining defects written down, or run again with --extend "reason".')
        return 3
    n = len(B['passes']) + 1
    scene, log = os.path.join(out, f'_prepare_{os.getpid()}.blend'), os.path.join(out, 'pass.log')
    open(log, 'w').close()
    for f in os.listdir(out):                                  # scene left by a pass that was killed: heavy, useless
        if f.startswith('_prepare_') and time.time() - os.path.getmtime(os.path.join(out, f)) > a.wait + a.timeout:
            os.unlink(os.path.join(out, f))
    render = os.path.join(HERE, 'face_render.py')
    try:
        c = step('forms (CPU)', [a.blender, '-b', '--factory-startup', '--python-exit-code', '3', '--python', render, '--', module, *a.modes, '--prepare', scene], log)
        if c:
            return c
        t0 = time.time()
        c = step('images (GPU, waiting included)', [sys.executable, lock, 'run', '--lock', a.lock, '--role', a.role, '--wait', str(a.wait), '--timeout', str(a.timeout), '--',
                                                      a.blender, '-b', '--factory-startup', scene, '--python-exit-code', '3', '--python', render, '--', '--render'], log)
        if c:
            return c
    finally:
        if os.path.exists(scene):
            os.unlink(scene)
    sheets = [m for m in a.modes if m in ('forms', 'bands', 'expressions', 'color', 'closeup')]
    if not sheets:
        print('single expressions: no sheet, no pass counted')
        return 0
    R = json.load(open(os.path.join(out, 'renders.json'), encoding='utf-8'))
    prefix = dict(forms='grey_', bands='bands_', expressions='expr_', color='color_', closeup='closeup_')[sheets[0]]
    version = max((k for k in R['images'] if k.startswith(prefix)), key=lambda k: os.path.getmtime(os.path.join(out, k + '.png')))
    c = step('sheets', [sys.executable, os.path.join(HERE, 'face_sheets.py'), module, *sheets, '--version', R['images'][version]], log)
    if c:
        return c
    made, seen = [], []
    for name in ['sheet_' + m for m in sheets] + (['color_large'] if 'color' in sheets else []):
        dst = os.path.join(keep, f'{n:02d}_{name}.png')
        shutil.copyfile(os.path.join(out, name + '.png'), dst)
        made.append(name)
        old = next((os.path.join(keep, f"{x['n']:02d}_{name}.png") for x in reversed(B['passes']) if name in x['sheets']), None)
        d = change(old, dst) if old and os.path.isfile(old) and 'closeup' not in name else None      # the close-up exaggerates everything, it is no use for comparing
        if d:
            seen.append(d)
            print(f'CHANGE {name}: {d[0]:.2f} % of the pixels, {d[1]:.0f} % in the most changed tile')
    B['passes'].append(dict(n=n, time=time.strftime('%Y-%m-%d %H:%M'), modes=a.modes, sheets=made, change=[[round(x, 2) for x in d] for d in seen], reason=a.extend))
    json.dump(B, open(book, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    left = a.max - (n - B['start'])
    print(f'PASS {n} finished, {left} left before the limit')
    if seen and max(d[0] for d in seen) < SEEN and max(d[1] for d in seen) < LOCAL:
        print("BARELY VISIBLE DIFFERENCE with the previous pass: deliver, unless a defect is blocking.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
