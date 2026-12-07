"""Headless Blender micro-fixtures (CPU, nothing rendered).

Skipped unless BLENDER_EXECUTABLE names a Blender binary; the path is never guessed.
"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from _helpers import PILOT, blender_executable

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


if __name__ == '__main__':
    unittest.main()
