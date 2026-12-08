"""Behaviour tests for three-d-mise-en-scene/scripts/edl_check.py (stdlib only, JSON inputs).

They assert the checks the directing skill relies on: a valid one-pass staging passes, a reveal
before its prerequisite and an out-of-bounds play rate block, and the shared timeline exported for
titles carries the cut frames and the final shot.
"""
import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path

from _helpers import SKILLS, load_script

edl_check = load_script(SKILLS / 'three-d-mise-en-scene' / 'scripts' / 'edl_check.py')

EVENTS = {'fps': 24, 'events': [
    {'id': 'setup', 'intent': 'suspense', 'source_window_s': [2.0, 4.0], 'priority': 'high',
     'required': True, 'min_read_s': 1.0},
    {'id': 'payoff', 'intent': 'relief', 'source_window_s': [6.0, 6.5], 'priority': 'high',
     'required': True, 'min_read_s': 0.5, 'requires': ['setup'], 'reveal_not_before_event': 'setup'},
]}
EDL = {'fps': 24, 'duration_s': [9.0, 10.5], 'rate_bounds': [0.15, 3.0], 'min_shot_s': 0.25, 'shots': [
    {'id': 'S01', 'take': 'wide', 'screen': [0.0, 2.5], 'source': [0.0, 2.5], 'intent': 'geography', 'prediction': 'p'},
    {'id': 'S02', 'take': 'detail', 'screen': [2.5, 4.5], 'source': [2.5, 4.5], 'intent': 'suspense', 'prediction': 'p'},
    {'id': 'S03', 'take': 'follow', 'screen': [4.5, 6.0], 'source': [4.5, 6.0], 'intent': 'energy', 'prediction': 'p'},
    {'id': 'S04', 'take': 'insert', 'screen': [6.0, 7.5], 'source': [6.0, 6.6], 'intent': 'suspense', 'prediction': 'p',
     'justification_retiming': 'make the pass readable'},
    {'id': 'S05', 'take': 'wide_end', 'screen': [7.5, 10.0], 'source': [6.6, 9.1], 'intent': 'relief', 'prediction': 'p'},
]}


class EdlCheck(unittest.TestCase):
    def run_check(self, edl, events=EVENTS):
        return edl_check.check(copy.deepcopy(events), copy.deepcopy(edl))

    def test_valid_single_staging_passes_without_warnings(self):
        errs, warns, stats, *_ = self.run_check(EDL)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])
        self.assertEqual(stats['retimed'], ['S04'])

    def test_reveal_before_prerequisite_blocks(self):
        edl = copy.deepcopy(EDL)
        # Show the payoff window first: flash-forward without declaring it.
        edl['shots'][0] = dict(edl['shots'][0], source=[6.0, 8.5], flashback=True)
        errs, *_ = self.run_check(edl)
        self.assertTrue(any('before prerequisite setup' in e for e in errs), errs)

    def test_rate_outside_bounds_blocks_and_unjustified_retime_warns(self):
        edl = copy.deepcopy(EDL)
        edl['shots'][3] = {k: v for k, v in edl['shots'][3].items() if k != 'justification_retiming'}
        edl['shots'][3]['source'] = [6.0, 6.1]   # 0.1 s over 1.5 s = 0.07x
        errs, warns, *_ = self.run_check(edl)
        self.assertTrue(any('play rate' in e for e in errs), errs)
        self.assertTrue(any('without justification_retiming' in w for w in warns), warns)

    def test_shared_timeline_and_render_map_agree(self):
        with tempfile.TemporaryDirectory() as tmp:
            ev, edl = Path(tmp) / 'events.json', Path(tmp) / 'edl.json'
            ev.write_text(json.dumps(EVENTS), encoding='utf-8')
            edl.write_text(json.dumps(EDL), encoding='utf-8')
            tl_path, map_path = Path(tmp) / 'timeline.json', Path(tmp) / 'map.json'
            with contextlib.redirect_stdout(io.StringIO()):
                code = edl_check.main(['--events', str(ev), '--edl', str(edl), '--export-timeline', str(tl_path),
                                       '--export-map', str(map_path)])
            self.assertEqual(code, 0)
            tl = json.loads(tl_path.read_text(encoding='utf-8'))
            rows = json.loads(map_path.read_text(encoding='utf-8'))
        self.assertEqual(tl['cuts'], [61, 109, 145, 181])
        self.assertEqual(tl['final_shot'], {'id': 'S05', 'frame_start': 181, 'frame_end': 240})
        self.assertEqual(len(rows), tl['frame_end'])
        self.assertEqual([r['frame'] for r in rows if r['first_of_shot']][1:], tl['cuts'])

    def test_example_timeline_template_matches_the_example_edl(self):
        """templates/timeline.example.json is the export of templates/edl.yaml (same frames as EDL above)."""
        tl = json.loads((SKILLS / 'three-d-mise-en-scene' / 'templates' / 'timeline.example.json')
                        .read_text(encoding='utf-8'))
        self.assertEqual(tl['cuts'], [61, 109, 145, 181])
        self.assertEqual(tl['final_shot']['frame_end'], tl['frame_end'])


if __name__ == '__main__':
    unittest.main()
