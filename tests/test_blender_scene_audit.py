"""Real headless Blender runs of blender_scene_audit.py on micro-fixtures (CPU, nothing rendered).

Skipped unless BLENDER_EXECUTABLE names a Blender binary; the path is never guessed.
"""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from _helpers import PILOT, REPO, blender_executable

BLENDER = blender_executable()
AUDIT = PILOT / 'scripts' / 'blender_scene_audit.py'
FIXTURES = REPO / 'tests' / 'blender_audit_fixtures.py'
SAFE = ['--background', '--factory-startup', '--disable-autoexec']


def last_json_line(text):
    for line in reversed(text.splitlines()):
        if line.startswith('{'):
            return json.loads(line)
    raise AssertionError('no JSON line in output:\n' + text[-2000:])


@unittest.skipUnless(BLENDER, 'set BLENDER_EXECUTABLE to run the Blender audit fixtures')
class SceneAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name) / 'fixtures'
        proc = subprocess.run([str(BLENDER), *SAFE, '--python-exit-code', '2', '--python', str(FIXTURES),
                               '--', '--out', str(cls.dir)], capture_output=True, text=True, timeout=600)
        assert proc.returncode == 0 and 'FIXTURES_DONE' in proc.stdout, proc.stdout[-3000:] + proc.stderr[-3000:]
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def audit(self, fixture, *args, report=True):
        type(self).n += 1
        cmd = [str(BLENDER), *SAFE, str(self.dir / f'{fixture}.blend'), '--python-exit-code', '2',
               '--python', str(AUDIT), '--']
        out = Path(self.tmp.name) / f'report_{self.n}.json'
        if report:
            cmd += ['--report', str(out)]
        proc = subprocess.run(cmd + list(args), capture_output=True, text=True, timeout=300)
        if not report:
            return proc, {}
        if not out.is_file():
            self.fail('no report written:\n' + proc.stdout[-2000:] + proc.stderr[-2000:])
        return proc, json.loads(out.read_text(encoding='utf-8'))

    def check(self, data, name):
        return next(c for c in data['checks'] if c['check'] == name)

    # --- 1. argument and exception handling ------------------------------------------------
    def test_bad_arguments_exit_2_with_json_error(self):
        for args in (['--expect-fps', 'abc'], ['--expect-fps', 'nan'], ['--expect-fps', '0'],
                     ['--expect-frames', '1.5'], ['--expect-frames', '0'], ['--expect-resolution', '1920'],
                     ['--expect-resolution', '0x1080'], ['--prominence', '-1'], ['--bogus'], ['--report']):
            with self.subTest(args=args):
                proc, _ = self.audit('clean', *args, report=False)
                self.assertEqual(proc.returncode, 2, proc.stdout[-1500:] + proc.stderr[-1500:])
                err = last_json_line(proc.stdout)
                self.assertEqual(err['status'], 'ERROR')
                self.assertNotIn('Traceback', proc.stdout + proc.stderr)

    def test_runtime_exception_exits_2_with_json_error(self):
        missing_dir = Path(self.tmp.name) / 'no_such_dir' / 'r.json'
        proc, _ = self.audit('clean', '--report', str(missing_dir), report=False)
        self.assertEqual(proc.returncode, 2, proc.stdout[-1500:] + proc.stderr[-1500:])
        self.assertEqual(last_json_line(proc.stdout)['status'], 'ERROR')
        existing = Path(self.tmp.name) / 'exists.json'
        existing.write_text('{}', encoding='utf-8')
        proc, _ = self.audit('clean', '--report', str(existing), report=False)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(existing.read_text(encoding='utf-8'), '{}')  # never overwritten

    def test_clean_file_passes_exit_0(self):
        proc, data = self.audit('clean', '--expect-packed', '--expect-no-scripts', '--expect-fps', '24')
        self.assertEqual(proc.returncode, 0, proc.stdout[-2000:] + proc.stderr[-2000:])
        self.assertEqual(data['status'], 'PASS')

    def test_failed_expectation_exits_1(self):
        proc, data = self.audit('clean', '--expect-fps', '30')
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(data['status'], 'FAIL')

    def test_no_blend_loaded_is_an_error(self):
        """Without a .blend, the factory startup scene must not be audited as a PASS."""
        report = Path(self.tmp.name) / 'no_blend.json'
        proc = subprocess.run([str(BLENDER), *SAFE, '--python-exit-code', '2', '--python', str(AUDIT), '--',
                               '--report', str(report), '--expect-no-scripts', '--expect-packed'],
                              capture_output=True, text=True, timeout=300)
        self.assertEqual(proc.returncode, 2, proc.stdout[-1500:] + proc.stderr[-1500:])
        self.assertEqual(last_json_line(proc.stdout)['status'], 'ERROR')
        self.assertEqual(json.loads(report.read_text(encoding='utf-8'))['status'], 'ERROR')

    def test_saved_fixture_still_passes_and_is_unchanged(self):
        blend = self.dir / 'clean.blend'
        before = blend.read_bytes()
        proc, data = self.audit('clean', '--expect-no-scripts', '--expect-packed')
        self.assertEqual(proc.returncode, 0, proc.stdout[-2000:])
        self.assertEqual(data['status'], 'PASS')
        self.assertEqual(Path(data['facts']['file']).resolve(), blend.resolve())
        self.assertEqual(blend.read_bytes(), before)

    # --- 2. Python drivers on every ID type, embedded node trees included ---------------------
    def test_python_drivers_detected_on_any_datablock(self):
        for fixture, id_type in (('armature_python_driver', 'Armature'), ('curve_python_driver', 'Curve'),
                                 ('nodetree_python_driver', 'ShaderNodeTree')):
            with self.subTest(fixture=fixture):
                proc, data = self.audit(fixture, '--expect-no-scripts')
                self.assertEqual(proc.returncode, 1, proc.stdout[-1500:])
                check = self.check(data, 'replays_without_scripts')
                self.assertEqual(check['status'], 'FAIL')
                self.assertEqual(check['detail']['python_expression_drivers'], 1)
                self.assertEqual(check['detail']['examples'][0]['id_type'], id_type)
                self.assertEqual(data['facts']['drivers'], 1)  # embedded tree counted once

    def test_simple_expression_driver_is_not_python(self):
        proc, data = self.audit('simple_expression_driver', '--expect-no-scripts')
        self.assertEqual(proc.returncode, 0, proc.stdout[-2000:])
        self.assertEqual(data['facts']['drivers'], 1)
        self.assertEqual(data['facts']['scripted_drivers'], 0)
        self.assertEqual(data['facts']['simple_expression_drivers'], 1)

    # --- 3. external dependencies beyond images -----------------------------------------------
    def test_missing_volume_and_sound_fail(self):
        for fixture, kind in (('missing_vdb', 'volume'), ('missing_sound', 'sound')):
            with self.subTest(fixture=fixture):
                proc, data = self.audit(fixture)
                self.assertEqual(proc.returncode, 1, proc.stdout[-1500:])
                check = self.check(data, 'no_missing_external_files')
                self.assertEqual(check['status'], 'FAIL')
                self.assertIn(kind, {m['class'] for m in check['detail']['missing']})

    def test_present_external_volume_is_not_self_contained(self):
        proc, data = self.audit('external_vdb_present', '--expect-packed')
        self.assertEqual(self.check(data, 'no_missing_external_files')['status'], 'PASS')
        sc = self.check(data, 'self_contained')
        self.assertEqual(sc['status'], 'FAIL')
        self.assertEqual(proc.returncode, 1)

    def test_builtin_font_is_not_an_external_file(self):
        proc, data = self.audit('builtin_font', '--expect-packed')
        self.assertEqual(proc.returncode, 0, proc.stdout[-2000:])

    def test_image_sequence_frames_are_unverified_not_pass(self):
        proc, data = self.audit('image_sequence')
        self.assertEqual(self.check(data, 'no_missing_external_files')['status'], 'UNVERIFIED')
        self.assertEqual(data['status'], 'UNVERIFIED')
        self.assertEqual(proc.returncode, 1)

    # --- 4. simulation cache state ----------------------------------------------------------
    def test_unbaked_simulations_fail(self):
        for fixture in ('unbaked_fluid_replay', 'unbaked_fluid_modular', 'unbaked_cloth'):
            with self.subTest(fixture=fixture):
                proc, data = self.audit(fixture, '--expect-no-scripts')
                check = self.check(data, 'simulation_caches_baked')
                self.assertEqual(check['status'], 'FAIL', check)
                self.assertEqual(proc.returncode, 1)

    def test_geometry_nodes_simulation_is_not_observed(self):
        proc, data = self.audit('geometry_nodes_simulation', '--expect-no-scripts')
        check = self.check(data, 'simulation_caches_baked')
        self.assertEqual(check['status'], 'UNVERIFIED', check)
        self.assertEqual(data['status'], 'UNVERIFIED')
        self.assertEqual(proc.returncode, 1)


if __name__ == '__main__':
    unittest.main()
