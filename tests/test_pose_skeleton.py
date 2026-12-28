"""pose_skeleton_check.py: a pose close to its reference passes, a trunk too upright and a reversed knee do not."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import SKILLS

TOOL = SKILLS / 'three-d-body-animation' / 'scripts' / 'pose_skeleton_check.py'
REF = {'pelvis': [100, 200], 'neck': [200, 140], 'hip': [100, 205], 'knee': [130, 250], 'ankle': [105, 290], 'hand': [240, 290]}


class PoseSkeleton(unittest.TestCase):
    def check(self, **moved):
        with tempfile.TemporaryDirectory() as d:
            ref = {'size': [400, 300], 'poses': {'P1': REF}, 'height': 250, 'scale': {'P1': 1.0},
                   'segments': [['trunk', 'pelvis', 'neck'], ['thigh', 'hip', 'knee'], ['shin', 'knee', 'ankle']],
                   'bends': [['knee', 'hip', 'knee', 'ankle']], 'gaps': [['hand-pelvis', 'hand', 'pelvis']]}
            rig = {'size': [800, 600], 'poses': {'P1': {k: [2 * v for v in p] for k, p in {**REF, **moved}.items()}}}
            for n, x in (('ref', ref), ('rig', rig)):
                (Path(d) / f'{n}.json').write_text(json.dumps(x), encoding='utf-8')
            p = subprocess.run([sys.executable, str(TOOL), str(Path(d) / 'ref.json'), str(Path(d) / 'rig.json')], capture_output=True, text=True)
            return p.returncode, p.stdout

    def test_same_pose_at_another_image_size_passes(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn('SUMMARY PASS', out)

    def test_trunk_too_upright_is_found(self):
        code, out = self.check(neck=[150, 95])
        self.assertEqual(code, 2)
        self.assertIn("'trunk'", out)

    def test_reversed_knee_is_found(self):
        self.assertIn('REVERSED BEND', self.check(knee=[75, 250])[1])

    def test_short_stride_is_found(self):
        self.assertIn('hand-pelvis', self.check(hand=[190, 290])[1])


if __name__ == '__main__':
    unittest.main()
