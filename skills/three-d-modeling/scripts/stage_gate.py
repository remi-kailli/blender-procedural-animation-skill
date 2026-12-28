"""Stage gate: a project cannot start a stage while something it depends on is missing, unapproved or out of date.

Standard library only. The project holds stages.json (the plan) and stages_log.json (what happened, written here only).

    python stage_gate.py init TEMPLATE.json [--approver critic]    copy a plan into the current folder
    python stage_gate.py status                                    every stage, then the next thing to do
    python stage_gate.py check STAGE                               code 3 and the reasons when it may not start
    python stage_gate.py run STAGE -- COMMAND ...                  same check, then runs the command
    python stage_gate.py measure STAGE -- COMMAND ...              runs the measuring command and records its verdict
    python stage_gate.py done STAGE --author NAME [--gaps TEXT] [--not-checked TEXT ...]
    python stage_gate.py approve STAGE --quote "the client's exact words"
    python stage_gate.py approve STAGE --who NAME --report FILE    when the plan is approved by a critic
    python stage_gate.py reject STAGE --quote TEXT                 (or --who and --report)
    python stage_gate.py skip STAGE --reason TEXT --quote TEXT     (or --who and --report)
    python stage_gate.py replan --reason TEXT --quote TEXT         after an agreed change of stages.json
    python stage_gate.py report                                    done / skipped / not verified, first lines of every report

In a project script, first line of the work:   import stage_gate; stage_gate.require('expressions')

stages.json: {"project": "...", "approver": "client", "lang": "en", "stages": [
  {"id": "sheet", "title": "...", "needs": [], "inputs": ["ref/head.png"], "proofs": ["stages/sheet/*"], "approval": true}]}
inputs and proofs are patterns relative to stages.json; proofs defaults to stages/<id>/*. Put there what the approver
is shown. When one of these files changes, the stage and its approval fall, and so does everything built on it.

"measure": "pose_skeleton_check" in a stage: done is refused until a command containing that word was run through
measure on the current files. Its exit code is 0 (within limits) or 2 (gaps remain); with 2, --gaps says which ones
and why, and the report shows them. Looking at two pictures is not a measure.

What it cannot do: stop someone from writing another script, or from inventing a quote. The quotes are printed in the
report so that the client recognises them, and a separate checker compares the log with the conversation.
"""
import argparse
import glob
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

PLAN, LOG, REFUSED = 'stages.json', 'stages_log.json', 3
WORDS = {'en': ('DONE', 'SKIPPED', 'NOT VERIFIED', 'none', 'approved', 'agreed', 'not checked', 'gaps'),
         'fr': ('FAIT', 'SAUTÉ', 'NON VÉRIFIÉ', 'rien', 'validé', 'accord', 'non contrôlé', 'écarts')}


class Refused(Exception):
    pass


def find(start=None):
    """The closest stages.json, here or in a parent folder."""
    here = Path(start or '.').resolve()
    for d in (here, *here.parents):
        if (d / PLAN).is_file():
            return d
    raise Refused(f'no {PLAN} from {here} upwards: create the plan first (init), nothing starts without it')


class Gate:
    def __init__(self, root):
        self.root = Path(root)
        self.plan = json.loads((self.root / PLAN).read_text(encoding='utf-8'))
        self.stages = {s['id']: s for s in self.plan['stages']}
        if len(self.stages) != len(self.plan['stages']):
            raise Refused('two stages share an id')
        seen = set()
        for s in self.plan['stages']:                   # a stage may only need earlier ones: no loop possible
            unknown = set(s.get('needs', [])) - seen
            if unknown:
                raise Refused(f"{s['id']} needs {', '.join(sorted(unknown))}, which is not an earlier stage")
            seen.add(s['id'])
        f = self.root / LOG
        self.log = json.loads(f.read_text(encoding='utf-8')) if f.is_file() else []
        self.client = self.plan.get('approver', 'client') == 'client'

    # -------------------------------------------------------------- facts
    def shape(self):
        return hashlib.sha256(json.dumps([self.plan['stages'], self.client], sort_keys=True).encode()).hexdigest()

    def files(self, sid):
        """{relative path: hash} of the inputs and proofs; a pattern that matches nothing is an error"""
        s, out = self.stages[sid], {}
        for kind in ('inputs', 'proofs'):
            for pattern in s.get(kind, [f'stages/{sid}/*'] if kind == 'proofs' else []):
                found = [p for p in sorted(glob.glob(str(self.root / pattern), recursive=True)) if Path(p).is_file()]
                if not found:
                    raise Refused(f'{sid}: {kind[:-1]} missing, nothing matches {pattern}')
                out.update({Path(p).relative_to(self.root).as_posix(): hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in found})
        return out

    def last(self, sid, *kinds):
        return next(((k, e) for k, e in reversed(list(enumerate(self.log))) if e['stage'] == sid and e['event'] in kinds), (None, None))

    def mark(self, sid):
        """What later stages were built on: changes only when the content of the stage changes."""
        _, e = self.last(sid, 'done', 'skip')
        return None if e is None else 'skip' if e['event'] == 'skip' else hashlib.sha256(json.dumps(e['files'], sort_keys=True).encode()).hexdigest()

    def state(self, sid):
        """(state, why); the good ones are done, approved, skipped"""
        k, e = self.last(sid, 'done', 'skip')
        if e is None:
            return 'todo', 'not started'
        if e['event'] == 'skip':
            return 'skipped', e['reason']
        for n in self.stages[sid].get('needs', []):
            if not self.ok(n):
                return 'stale', f'{n} is no longer valid'
            if e['basis'].get(n) != self.mark(n):
                return 'stale', f'{n} changed since'
        try:
            now = self.files(sid)
        except Refused as x:
            return 'stale', str(x)
        moved = sorted(f for f in set(now) | set(e['files']) if now.get(f) != e['files'].get(f))
        if moved:
            return 'stale', 'changed since: ' + ', '.join(moved[:4])
        if not self.stages[sid].get('approval'):
            return 'done', ''
        j, a = self.last(sid, 'approve', 'reject')
        if a is None or j < k:
            return 'waiting', f"approval by the {'client' if self.client else 'critic'}"
        return ('approved', '') if a['event'] == 'approve' else ('rejected', a.get('quote') or a['report'])

    def ok(self, sid):
        return self.state(sid)[0] in ('done', 'approved', 'skipped')

    def refusals(self, sid):
        if sid not in self.stages:
            return [f"unknown stage {sid}; known: {', '.join(self.stages)}"]
        E = [f"{n} is {self.state(n)[0]}: {self.state(n)[1]}" for n in self.stages[sid].get('needs', []) if not self.ok(n)]
        p = next((e for e in reversed(self.log) if e['event'] in ('init', 'replan')), None)
        if p is None:
            E.append('the plan was never registered: use init')
        elif p['shape'] != self.shape():
            E.append(f'{PLAN} was changed without agreement: use replan')
        return E

    # -------------------------------------------------------------- events
    def write(self, event, sid=None, **k):
        self.log.append(dict(event=event, stage=sid, when=time.strftime('%Y-%m-%d %H:%M'), **k))
        t = self.root / (LOG + '.tmp')
        t.write_text(json.dumps(self.log, ensure_ascii=False, indent=1), encoding='utf-8')
        t.replace(self.root / LOG)

    def check(self, sid):
        E = self.refusals(sid)
        if E:
            raise Refused(f'STAGE {sid} REFUSED\n' + '\n'.join('  - ' + x for x in E))

    def agreement(self, quote, who, report, author=None):
        """The client's words, or a critic who is not the author, with a written report."""
        if self.client:
            if not (quote or '').strip():
                raise Refused("needs --quote with the client's exact words; no answer is not an agreement")
            return dict(quote=quote.strip())
        if not (who or '').strip() or not report or not (self.root / report).is_file():
            raise Refused('needs --who and --report, an existing file written by the critic')
        if author and who.strip().lower() == author.lower():
            raise Refused(f'{who} made this stage and cannot approve it')
        return dict(who=who.strip(), report=str(report), report_hash=hashlib.sha256((self.root / report).read_bytes()).hexdigest())

    def measure(self, sid, cmd):
        """Run the measuring command, keep its verdict with the hash of the files it was run on."""
        self.check(sid)
        word = self.stages[sid].get('measure')
        if not word:
            raise Refused(f'{sid} asks for no measure in {PLAN}')
        if not any(word in c for c in cmd):
            raise Refused(f'{sid} must be measured with {word}')
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        text = p.stdout.decode('utf-8', 'replace')
        lines = [x.strip() for x in text.splitlines() if x.strip()]
        if p.returncode not in (0, 2) or not lines:
            raise Refused(f'{text}\nthe measure failed (code {p.returncode}): nothing recorded')
        verdict = next((x for x in reversed(lines) if x.startswith('SUMMARY')), lines[-1])
        self.write('measure', sid, command=' '.join(cmd), code=p.returncode, verdict=verdict, files=self.files(sid))
        return text

    def measured(self, sid, gaps):
        """The last measure, if it still describes the files; refuses otherwise."""
        word = self.stages[sid].get('measure')
        if not word:
            return {}
        _, e = self.last(sid, 'measure')
        if e is None:
            raise Refused(f'{sid}: not measured; run measure {sid} -- ... {word} ..., a comparison by eye does not count')
        if e['files'] != self.files(sid):
            raise Refused(f'{sid}: files changed since the measure, measure again')
        if e['code'] and not (gaps or '').strip():
            raise Refused(f"{sid}: {e['verdict']}; correct, or say with --gaps which gaps remain and why")
        return dict(verdict=e['verdict'], gaps=(gaps or '').strip() if e['code'] else '')

    def done(self, sid, author, not_checked=(), gaps=None):
        self.check(sid)
        self.write('done', sid, author=author, files=self.files(sid), not_checked=list(not_checked), **self.measured(sid, gaps),
                   basis={n: self.mark(n) for n in self.stages[sid].get('needs', [])})

    def judge(self, event, sid, quote=None, who=None, report=None):
        st, why = self.state(sid) if sid in self.stages else ('unknown', '')
        if st not in ('waiting', 'approved', 'rejected'):
            raise Refused(f'{sid} is {st} {why}: nothing to approve')
        self.write(event, sid, **self.agreement(quote, who, report, self.last(sid, 'done')[1]['author']))

    def skip(self, sid, reason, **k):
        if sid not in self.stages:
            raise Refused(f'unknown stage {sid}')
        if not reason.strip():
            raise Refused('needs a reason')
        self.write('skip', sid, reason=reason, **self.agreement(**k))

    # -------------------------------------------------------------- text
    def report(self):
        W = WORDS[self.plan.get('lang', 'en')]
        A, B, C = [], [], []
        for sid, s in self.stages.items():
            st, why = self.state(sid)
            _, d = self.last(sid, 'done')
            if st == 'skipped':
                e = self.last(sid, 'skip')[1]
                B.append(f"{s['title']} : {why} ({W[5]} : {e.get('quote') or e['who']})")
            elif st in ('done', 'approved'):
                a = self.last(sid, 'approve')[1] if st == 'approved' else None
                A.append(s['title'] + (f" ({W[4]} : « {a['quote']} »)" if a and 'quote' in a else f" ({W[4]} : {a['who']})" if a else ''))
                if d.get('verdict'):
                    A[-1] += f" [{d['verdict']}]"
                C += [f"{s['title']} : {W[7]}, {d['gaps']}"] if d.get('gaps') else []
                C += [f"{s['title']} : {W[6]}, {x}" for x in d.get('not_checked', [])]
            else:
                C.append(f"{s['title']} : {st}, {why}")
        return '\n'.join(f'{w}\n' + '\n'.join('  - ' + x for x in L or [W[3]]) for w, L in zip(W, (A, B, C)))

    def status(self):
        L = [f'{sid:18s} {st:9s} {why}' for sid in self.stages for st, why in [self.state(sid)]]
        todo = [sid for sid in self.stages if not self.ok(sid)]
        ready = [sid for sid in todo if not self.refusals(sid)]
        L.append('NEXT ' + (', '.join(f'{x} ({self.state(x)[0]})' for x in ready) or ('nothing can start' if todo else 'all stages are complete')))
        return '\n'.join(L)


def require(sid, start=None):
    """First line of a project script: stops the program when the stage may not start."""
    try:
        Gate(find(start)).check(sid)
    except Refused as x:
        raise SystemExit(str(x))


def init(template, folder='.', approver=None):
    folder = Path(folder)
    if (folder / PLAN).exists():
        raise Refused(f'{folder / PLAN} already exists')
    plan = json.loads(Path(template).read_text(encoding='utf-8'))
    if approver:
        plan['approver'] = approver
    (folder / PLAN).write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding='utf-8')
    g = Gate(folder)
    g.write('init', shape=g.shape())
    return g


def main(argv=None):
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, 'reconfigure'):
            f.reconfigure(encoding='utf-8', errors='replace')
    argv = list(sys.argv[1:] if argv is None else argv)
    argv, cmd = (argv[:argv.index('--')], argv[argv.index('--') + 1:]) if '--' in argv else (argv, [])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('action', choices=['init', 'status', 'check', 'run', 'measure', 'done', 'approve', 'reject', 'skip', 'replan', 'report'])
    p.add_argument('target', nargs='?')
    for x in ('author', 'quote', 'who', 'report', 'reason', 'approver', 'root', 'gaps'):
        p.add_argument('--' + x)
    p.add_argument('--not-checked', nargs='*', default=[])
    a = p.parse_args(argv)
    try:
        if a.action == 'init':
            print(init(a.target, a.root or '.', a.approver).status())
            return 0
        g = Gate(a.root or find())
        if a.action in ('check', 'run', 'measure', 'done', 'approve', 'reject', 'skip') and not a.target:
            raise Refused('name the stage')
        k = dict(quote=a.quote, who=a.who, report=a.report)
        if a.action == 'run':
            g.check(a.target)
            if not cmd:
                raise Refused('no command after --')
            return subprocess.run(cmd).returncode
        if a.action == 'measure':
            print(g.measure(a.target, cmd))
        elif a.action == 'check':
            g.check(a.target)
            print(f'STAGE {a.target} MAY START')
        elif a.action == 'done':
            if not a.author:
                raise Refused('needs --author')
            g.done(a.target, a.author, a.not_checked, a.gaps)
        elif a.action in ('approve', 'reject'):
            g.judge(a.action, a.target, **k)
        elif a.action == 'skip':
            g.skip(a.target, a.reason or '', **k)
        elif a.action == 'replan':
            if not (a.reason or '').strip():
                raise Refused('needs a reason')
            g.write('replan', reason=a.reason, shape=g.shape(), **g.agreement(**k))
        if a.action == 'report':
            print(g.report())
        elif a.action != 'check':
            print(g.status())
        return 0
    except Refused as x:
        print(x)
        return REFUSED


if __name__ == '__main__':
    sys.exit(main())
