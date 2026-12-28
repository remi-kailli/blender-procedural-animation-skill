"""Share one GPU (or any machine resource) between agents. The lock is released when the command ends, fails, times out or is interrupted.
python gpu_lock.py run --lock LOCKFILE --role NAME [--wait 540] [--timeout 0] [--min-free-mb 0] -- COMMAND ...
python gpu_lock.py status --lock LOCKFILE      who holds the lock, who waits, in order
python gpu_lock.py report --lock LOCKFILE      time waited and held, per role (from LOCKFILE.log)
Requests are served in order of arrival (tickets in LOCKFILE.queue). A lock whose process no longer exists is reported stale and taken over. Exit 75 = resource still busy after --wait. Never kills a program it did not start."""
import argparse, json, os, shutil, subprocess, sys, time

SILENT = 60                                                         # seconds without a sign of life before a ticket is ignored


def alive(pid):
    if os.name == 'nt':                                             # os.kill(pid, 0) is not a harmless probe on Windows
        import ctypes; from ctypes import wintypes
        k = ctypes.WinDLL('kernel32', use_last_error=True); k.OpenProcess.restype = wintypes.HANDLE; h = k.OpenProcess(0x1000, False, pid)
        if not h: return ctypes.get_last_error() == 5
        c = wintypes.DWORD(); ok = k.GetExitCodeProcess(wintypes.HANDLE(h), ctypes.byref(c)); k.CloseHandle(wintypes.HANDLE(h)); return bool(ok) and c.value == 259
    try: os.kill(pid, 0); return True
    except ProcessLookupError: return False
    except PermissionError: return True


def read(lock):
    try:
        with open(lock, encoding='utf-8') as f: return json.load(f)
    except FileNotFoundError: return None
    except (ValueError, OSError): return {'role': '?', 'pid': 0, 'since': '?'}


def free_mb():
    if not shutil.which('nvidia-smi'): return None
    q = subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True); v = [int(x) for x in q.stdout.split() if x.isdigit()]; return max(v) if v else None


def take(lock, role):
    old = read(lock)
    if old:
        if old['pid'] == 0 and time.time() - os.path.getmtime(lock) < 5: return False      # another process is writing it
        if alive(old['pid']) and old['pid']: return False
        print(f"STALE lock of {old['role']} (process {old['pid']} gone), taken over", flush=True)
        try: os.unlink(lock)
        except FileNotFoundError: pass
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except (FileExistsError, PermissionError): return False
    with os.fdopen(fd, 'w', encoding='utf-8') as f: json.dump({'role': role, 'pid': os.getpid(), 'since': time.strftime('%Y-%m-%d %H:%M:%S')}, f)
    return True


def enqueue(lock, role):
    d = lock + '.queue'; os.makedirs(d, exist_ok=True); t = os.path.join(d, f'{time.time_ns():020d}-{os.getpid()}'); beat(t, role); return t


def beat(ticket, role):
    """a waiting process refreshes its ticket; one left untouched belongs to a dead process"""
    try: os.utime(ticket)
    except OSError:
        os.makedirs(os.path.dirname(ticket), exist_ok=True)
        with open(ticket, 'w', encoding='utf-8') as f: f.write(role)


def drop(ticket):
    try: os.unlink(ticket)
    except OSError: pass


def waiting(lock, before=None):
    """roles in the queue, oldest first; only those ahead of the given ticket if there is one"""
    d = lock + '.queue'; roles = []
    for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        p = os.path.join(d, n)
        if before and n >= os.path.basename(before): break
        try:
            if time.time() - os.path.getmtime(p) > SILENT or not alive(int(n.rsplit('-', 1)[1])): drop(p); continue
            with open(p, encoding='utf-8') as f: roles.append(f.read() or '?')
        except (OSError, ValueError): pass
    return roles


def report(lock):
    total = {}
    try:
        with open(lock + '.log', encoding='utf-8') as f: rows = [json.loads(x) for x in f if x.strip()]
    except FileNotFoundError: print('no log yet'); return
    for x in rows:
        t = total.setdefault(x['role'], [0, 0, 0, 0]); t[0] += 1; t[1] += x['waited']; t[2] += x['held']; t[3] += x['code'] != 0
    print('role | runs | waited min | held min | failed or given up')
    for k, t in sorted(total.items(), key=lambda q: -q[1][2]): print(f'{k} | {t[0]} | {t[1] / 60:.1f} | {t[2] / 60:.1f} | {t[3]}')


def job_for(child):
    """Windows: put the command in a job object, so every process it starts dies with it, even when the parent link is lost (POSIX shells do that)."""
    if os.name != 'nt': return None
    import ctypes; from ctypes import wintypes as w
    class Basic(ctypes.Structure): _fields_ = [('a', ctypes.c_int64), ('b', ctypes.c_int64), ('flags', w.DWORD), ('c', ctypes.c_size_t), ('d', ctypes.c_size_t), ('e', w.DWORD), ('f', ctypes.c_size_t), ('g', w.DWORD), ('h', w.DWORD)]
    class Extended(ctypes.Structure): _fields_ = [('basic', Basic), ('io', ctypes.c_uint64 * 6), ('m', ctypes.c_size_t * 4)]
    k = ctypes.WinDLL('kernel32', use_last_error=True); k.CreateJobObjectW.restype = w.HANDLE; k.CreateJobObjectW.argtypes = [ctypes.c_void_p, w.LPCWSTR]; k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
    k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]; k.TerminateJobObject.argtypes = [w.HANDLE, w.UINT]; job = k.CreateJobObjectW(None, None); info = Extended(); info.basic.flags = 0x2000      # kill on close
    ok = job and k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)) and k.AssignProcessToJobObject(job, int(child._handle))
    if not ok: print('WARNING: no job object, children of the command may survive a timeout', flush=True); return None
    return lambda: k.TerminateJobObject(job, 1)


def start(cmd):
    """Windows: start suspended, join the job, then resume. Joining after the start would miss the processes already launched."""
    if os.name != 'nt': return subprocess.Popen(cmd, start_new_session=True), None
    import ctypes
    child = subprocess.Popen(cmd, creationflags=0x4)
    try: end_job = job_for(child)
    finally: ctypes.WinDLL('ntdll').NtResumeProcess(ctypes.c_void_p(int(child._handle)))
    return child, end_job


def stop_tree(child, end_job):
    """only the command started here, with its own children (a shell may have launched the renderer)"""
    if end_job: end_job()
    elif os.name == 'nt': subprocess.run(['taskkill', '/T', '/F', '/PID', str(child.pid)], capture_output=True)
    else:
        import signal
        try: os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError: pass
    child.wait()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('mode', choices=['run', 'status', 'report']); p.add_argument('--lock', required=True); p.add_argument('--role', default='agent')
    p.add_argument('--wait', type=float, default=540); p.add_argument('--timeout', type=float, default=0); p.add_argument('--min-free-mb', type=int, default=0); argv = sys.argv[1:]; cut = argv.index('--') if '--' in argv else len(argv)
    a = p.parse_args(argv[:cut]); cmd = argv[cut + 1:]
    if a.mode == 'status':
        o = read(a.lock); print('free' if not o else f"{'held' if alive(o['pid']) else 'STALE'} by {o['role']} since {o['since']} (process {o['pid']})", '| free GPU memory MB:', free_mb(), '| waiting:', ', '.join(waiting(a.lock)) or 'nobody'); return 0
    if a.mode == 'report': report(a.lock); return 0
    if not cmd: p.error('no command after --')
    asked = time.time(); end = asked + a.wait; ticket = enqueue(a.lock, a.role); told = False

    def log(began, code):
        try:
            with open(a.lock + '.log', 'a', encoding='utf-8') as f: f.write(json.dumps({'role': a.role, 'asked': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(asked)), 'waited': round(began - asked, 1), 'held': round(time.time() - began, 1), 'code': code}) + '\n')
        except OSError: pass

    try:
        while True:
            beat(ticket, a.role); m = free_mb() if a.min_free_mb else None; enough = m is None or m >= a.min_free_mb
            first = waiting(a.lock, ticket)
            if enough and not first and take(a.lock, a.role): break
            if not enough and not first: drop(ticket)                    # too little memory for this one: let the next pass, keep the rank
            if time.time() > end:
                o = read(a.lock); print('BUSY:', (f"held by {o['role']} since {o['since']}" if o else f'only {m} MB free on the GPU, another program is using it' if not enough else 'lock free but others are first') + (f', {len(first)} ahead: ' + ', '.join(first) if first else ''), flush=True); log(time.time(), 75); return 75
            if not told and time.time() - asked > 5: told = True; o = read(a.lock); print('QUEUED:', f"card held by {o['role']}" if o else 'card free', f'and {len(first)} request(s) ahead', flush=True)
            time.sleep(min(2, max(.1, a.wait / 20)))
    finally: drop(ticket)
    began = time.time(); code = 1
    if began - asked > 5: print(f'LOCK obtained after {began - asked:.0f}s', flush=True)
    child = end_job = None
    try:
        child, end_job = start(cmd); code = child.wait(a.timeout or None); return code
    except subprocess.TimeoutExpired: print(f'TIMEOUT after {a.timeout:.0f}s, command stopped', flush=True); code = 124; return 124
    except FileNotFoundError as e: print(e, file=sys.stderr); return 127
    finally:
        if child and child.poll() is None: stop_tree(child, end_job)
        log(began, code)
        o = read(a.lock)
        if o and o['pid'] == os.getpid(): os.unlink(a.lock)


if __name__ == '__main__': raise SystemExit(main())
