"""Behaviour of stage_gate.py: what may start, what falls, who may approve. Standard library only."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import SKILLS, load_script

MODELING = SKILLS / 'three-d-modeling'
gate = load_script(MODELING / 'scripts' / 'stage_gate.py')
PLAN = {'project': 'test', 'stages': [
    {'id': 'sheet', 'title': 'Sheet', 'needs': [], 'approval': True},
    {'id': 'form', 'title': 'Form', 'needs': ['sheet']},
    {'id': 'faces', 'title': 'Faces', 'needs': ['form'], 'inputs': ['ref/head.txt'], 'approval': True}]}


class StageGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / 'plan.json').write_text(json.dumps(PLAN), encoding='utf-8')
        self.put('ref/head.txt')

    def put(self, name, text='x'):
        f = self.root / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding='utf-8')

    def start(self, **k):
        gate.init(self.root / 'plan.json', self.root, **k)

    def run_gate(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = gate.main([*args[:1], *args[1:2], '--root', str(self.root), *args[2:]])
        return code, out.getvalue()

    def state(self, sid):
        return gate.Gate(self.root).state(sid)[0]

    def make(self, sid, text='x'):
        self.put(f'stages/{sid}/proof.txt', text)
        return self.run_gate('done', sid, '--author', 'maker')

    def approved(self):
        self.start()
        self.make('sheet')
        self.assertEqual(self.run_gate('approve', 'sheet', '--quote', 'go')[0], 0)

    def test_nothing_starts_without_a_plan(self):
        with self.assertRaises(SystemExit) as x:
            gate.require('faces', self.root)
        self.assertIn('no stages.json', str(x.exception))

    def test_done_without_proof_is_refused(self):
        self.start()
        code, out = self.run_gate('done', 'sheet', '--author', 'maker')
        self.assertEqual(code, 3)
        self.assertIn('proof missing', out)

    def test_waiting_for_approval_blocks_the_next_stage(self):
        self.start()
        self.make('sheet')
        code, out = self.run_gate('check', 'form')
        self.assertEqual(code, 3)
        self.assertIn('sheet is waiting', out)
        self.assertEqual(self.make('form')[0], 3)
        with self.assertRaises(SystemExit):
            gate.require('form', self.root)

    def test_approval_needs_the_words_of_the_client(self):
        self.start()
        self.make('sheet')
        self.assertEqual(self.run_gate('approve', 'sheet')[0], 3)
        self.assertEqual(self.run_gate('approve', 'sheet', '--quote', '  ')[0], 3)
        self.assertEqual(self.run_gate('approve', 'sheet', '--quote', 'the second one')[0], 0)
        self.assertIsNone(gate.require('form', self.root))
        self.assertIn('the second one', self.run_gate('report')[1])

    def test_changed_proof_drops_the_approval_and_what_follows(self):
        self.approved()
        self.make('form')
        self.assertEqual(self.state('form'), 'done')
        self.put('stages/sheet/proof.txt', 'other')
        self.assertEqual((self.state('sheet'), self.state('form')), ('stale', 'stale'))
        self.make('sheet', 'other')
        self.assertEqual(self.state('sheet'), 'waiting')            # the old agreement does not cover the new file
        self.run_gate('approve', 'sheet', '--quote', 'yes')
        self.assertEqual(self.state('form'), 'stale')               # built on the previous sheet

    def test_changed_input_drops_the_stage(self):
        self.approved()
        self.make('form')
        self.make('faces')
        self.assertEqual(self.state('faces'), 'waiting')
        self.put('ref/head.txt', 'new head')
        self.assertEqual(self.state('faces'), 'stale')

    def test_rejection_blocks_until_a_new_approval(self):
        self.approved()
        self.run_gate('reject', 'sheet', '--quote', 'too thin')
        self.assertEqual(self.state('sheet'), 'rejected')
        self.assertEqual(self.run_gate('check', 'form')[0], 3)

    def test_skip_needs_an_agreement_and_stays_visible(self):
        self.approved()
        self.assertEqual(self.run_gate('skip', 'form', '--reason', 'late')[0], 3)
        self.assertEqual(self.run_gate('skip', 'form', '--reason', 'late', '--quote', 'skip it')[0], 0)
        self.assertEqual(self.run_gate('check', 'faces')[0], 0)
        out = self.run_gate('report')[1]
        self.assertIn('late', out.split('SKIPPED')[1].split('NOT VERIFIED')[0])

    def test_removing_a_stage_from_the_plan_is_noticed(self):
        self.start()
        p = json.loads((self.root / 'stages.json').read_text(encoding='utf-8'))
        p['stages'][1]['needs'] = []
        (self.root / 'stages.json').write_text(json.dumps(p), encoding='utf-8')
        code, out = self.run_gate('check', 'form')
        self.assertEqual(code, 3)
        self.assertIn('without agreement', out)
        self.assertEqual(gate.main(['replan', '--root', str(self.root), '--reason', 'no sheet', '--quote', 'fine']), 0)
        self.assertEqual(self.run_gate('check', 'form')[0], 0)

    def test_critic_is_never_the_author_and_leaves_a_report(self):
        self.start(approver='critic')
        self.make('sheet')
        self.assertEqual(self.run_gate('approve', 'sheet', '--quote', 'go')[0], 3)
        self.assertEqual(self.run_gate('approve', 'sheet', '--who', 'eye', '--report', 'none.txt')[0], 3)
        self.put('review.txt')
        self.assertEqual(self.run_gate('approve', 'sheet', '--who', 'Maker', '--report', 'review.txt')[0], 3)
        self.assertEqual(self.run_gate('approve', 'sheet', '--who', 'eye', '--report', 'review.txt')[0], 0)

    def test_run_starts_the_command_only_when_allowed(self):
        self.start()
        touch = [sys.executable, '-c', f'open({str(self.root / "ran")!r}, "w").close()']
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(gate.main(['run', 'form', '--root', str(self.root), '--', *touch]), 3)
            self.assertFalse((self.root / 'ran').exists())
            self.assertEqual(gate.main(['run', 'sheet', '--root', str(self.root), '--', *touch]), 0)
        self.assertTrue((self.root / 'ran').exists())

    def test_what_was_not_checked_is_in_the_report(self):
        self.approved()
        self.put('stages/form/proof.txt')
        self.run_gate('done', 'form', '--author', 'maker', '--not-checked', 'mouth width')
        self.assertIn('mouth width', self.run_gate('report')[1].split('NOT VERIFIED')[1])

    def measured_plan(self):
        plan = {'project': 't', 'stages': [{'id': 'poses', 'title': 'Poses', 'needs': [], 'measure': 'skeleton'}]}
        self.put('plan.json', json.dumps(plan))
        self.start()
        self.put('stages/poses/sheet.txt')

    def measure(self, code, text='SUMMARY REVISE 3 gaps', word='skeleton'):
        self.put(f'{word}.py', f"import sys\nprint({text!r})\nsys.exit({code})")
        return self.run_gate('measure', 'poses', '--', sys.executable, str(self.root / f'{word}.py'))

    def test_pose_stage_needs_a_measure_not_a_look(self):
        self.measured_plan()
        code, out = self.run_gate('done', 'poses', '--author', 'maker')
        self.assertEqual(code, gate.REFUSED)
        self.assertIn('by eye', out)
        self.assertEqual(self.measure(0, word='other')[0], gate.REFUSED)
        self.assertEqual(self.measure(1)[0], gate.REFUSED)                # a crash is not a measure
        self.assertEqual(self.run_gate('done', 'poses', '--author', 'maker')[0], gate.REFUSED)
        self.assertEqual(self.measure(0, 'SUMMARY PASS')[0], 0)
        self.assertEqual(self.run_gate('done', 'poses', '--author', 'maker')[0], 0)

    def test_remaining_gaps_are_written_and_reported(self):
        self.measured_plan()
        self.assertEqual(self.measure(2)[0], 0)
        self.assertEqual(self.run_gate('done', 'poses', '--author', 'maker')[0], gate.REFUSED)
        self.assertEqual(self.run_gate('done', 'poses', '--author', 'maker', '--gaps', 'arms longer than drawn')[0], 0)
        out = self.run_gate('report')[1]
        self.assertIn('SUMMARY REVISE 3 gaps', out)
        self.assertIn('arms longer than drawn', out)

    def test_measure_falls_when_the_poses_change(self):
        self.measured_plan()
        self.measure(0, 'SUMMARY PASS')
        self.put('stages/poses/sheet.txt', 'new poses')
        self.assertIn('measure again', self.run_gate('done', 'poses', '--author', 'maker')[1])

    def test_templates_are_valid_plans(self):
        for f in (MODELING / 'templates').glob('stages-*.json'):
            d = self.root / f.stem
            os.mkdir(d)
            self.assertIn('NEXT', gate.init(f, d).status(), f.name)


if __name__ == '__main__':
    unittest.main()
