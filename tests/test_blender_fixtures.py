"""Headless Blender micro-fixtures (CPU, nothing rendered).

Skipped unless BLENDER_EXECUTABLE names a Blender binary; the path is never guessed.
"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from _helpers import PILOT, SKILLS, blender_executable

BLENDER = blender_executable()


@unittest.skipUnless(BLENDER, 'set BLENDER_EXECUTABLE to run the Blender micro-fixtures')
class BlenderRecipes(unittest.TestCase):
    def test_documented_recipes_hold_on_this_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / 'run'
            proc = subprocess.run([str(BLENDER), '--background', '--factory-startup', '--disable-autoexec',
                                   '--python-exit-code', '2', '--python',
                                   str(PILOT / 'scripts' / 'blender_recipe_check.py'), '--', '--workdir', str(work)],
                                  capture_output=True, text=True, timeout=600)
            marker = proc.stdout.find('RECIPE_REPORT ')
            self.assertGreaterEqual(marker, 0, proc.stdout[-2000:] + proc.stderr[-2000:])
            text = proc.stdout[marker + len('RECIPE_REPORT '):]
            report, _ = json.JSONDecoder().raw_decode(text)
            failed = {k: v for k, v in report['recipes'].items() if v['status'] != 'PASS'}
            self.assertEqual(failed, {})
            self.assertEqual(proc.returncode, 0)
            self.assertFalse(report['rendered'])
            for name in ('reparent_keep_world', 'naive_parent_moves', 'world_to_camera_view',
                         'action_fcurves_access', 'wind_effector', 'cloth_bake_in_memory',
                         'simplify_properties', 'pack_copy_reopen', 'cloth_cache_after_reopen',
                         'audit_flags_missing_texture'):
                self.assertIn(name, report['recipes'])


@unittest.skipUnless(BLENDER, 'set BLENDER_EXECUTABLE to run the Blender micro-fixtures')
class LimbProbe(unittest.TestCase):
    """limb_probe.py on a neutral two-segment arm: a clean gesture passes, injected defects are found."""

    def probe(self, work, kind, *options):
        base = [str(BLENDER), '--background', '--factory-startup', '--disable-autoexec']
        scene, report = work / f'{kind}.blend', work / f'{kind}.json'
        made = subprocess.run(base + ['--python-exit-code', '3', '--python', str(Path(__file__).with_name('blender_limb_fixture.py')),
                                      '--', str(scene), kind], capture_output=True, text=True, timeout=300)
        self.assertEqual(made.returncode, 0, made.stdout[-1500:] + made.stderr[-1500:])
        run = subprocess.run([str(BLENDER), '--background', '--disable-autoexec', str(scene), '--python-exit-code', '3', '--python',
                              str(SKILLS / 'three-d-body-animation' / 'scripts' / 'limb_probe.py'), '--', 'Rig', '1-40',
                              '--report', str(report), *options], capture_output=True, text=True, timeout=300)
        return run.returncode, json.loads(report.read_text(encoding='utf-8')) if report.is_file() else None

    def test_clean_gesture_and_injected_defects(self):
        arm = ('--chain', 'up,low,hand', '--body', 'body', '--hold', '20-30', '--keys', 'up|low')
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            code, good = self.probe(work, 'good', *arm)
            chain = good['chains']['up,low,hand']
            self.assertEqual((code, good['status']), (0, 'PASS'))
            self.assertEqual(chain['screen_px_per_frame']['arriving_at'], 13)
            self.assertLess(chain['holds'][0]['drift'], 1e-4)
            self.assertEqual(good['keyed_almost_every_frame'], [])
            code, stretched = self.probe(work, 'stretch', *arm)
            self.assertEqual((code, stretched['status']), (1, 'FAIL'))
            self.assertAlmostEqual(stretched['chains']['up,low,hand']['lower']['worst_percent'], 40, delta=1)
            code, drift = self.probe(work, 'drift', *arm)
            self.assertGreater(drift['chains']['up,low,hand']['holds'][0]['drift'], 0.01)
            code, dead = self.probe(work, 'good', '--chain', 'idle,idle2')
            self.assertEqual((code, dead['status']), (1, 'FAIL'))


if __name__ == '__main__':
    unittest.main()
