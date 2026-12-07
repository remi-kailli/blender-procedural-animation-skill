import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from _helpers import PILOT, load_script

SCRIPT = PILOT / 'scripts' / 'approval_manifest.py'
am = load_script(SCRIPT)


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


class ApprovedFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / 'approved').mkdir()
        (self.root / 'approved' / 'still.png').write_bytes(b'\x89PNG approved pixels')
        (self.root / 'approved' / 'scene.blend').write_bytes(b'BLENDER approved scene')

    def tearDown(self):
        self.tmp.cleanup()

    def test_create_verify_detects_modification_and_missing(self):
        man = self.root / 'APPROVED_v001.json'
        r = run('create', '--root', self.root, '--out', man, 'approved/still.png', 'approved/scene.blend')
        self.assertEqual(r.returncode, 0, r.stderr)
        r = run('verify', '--manifest', man, '--root', self.root)
        self.assertEqual(r.returncode, 0, r.stdout)
        (self.root / 'approved' / 'still.png').write_bytes(b'\x89PNG silently re-rendered')
        r = run('verify', '--manifest', man, '--root', self.root)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout)['modified'], ['approved/still.png'])
        (self.root / 'approved' / 'scene.blend').unlink()
        self.assertEqual(json.loads(run('verify', '--manifest', man, '--root', self.root).stdout)['missing'],
                         ['approved/scene.blend'])

    def test_manifest_is_immutable(self):
        man = self.root / 'APPROVED.json'
        self.assertEqual(run('create', '--root', self.root, '--out', man, 'approved/still.png').returncode, 0)
        r = run('create', '--root', self.root, '--out', man, 'approved/still.png')
        self.assertEqual(r.returncode, 2)
        self.assertIn('immutable', r.stderr)


class FrameSequences(unittest.TestCase):
    def make(self, frames, content=lambda f: f'frame {f}'.encode()):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        d = Path(tmp.name)
        for f in frames:
            (d / f'frame_{f:04d}.png').write_bytes(content(f))
        return d

    def test_complete_sequence_from_fps_and_duration(self):
        d = self.make(range(0, 120))
        res = am.sequence(d, 'frame_####.png', 0, None, 24, 5, 1)
        self.assertEqual(res['status'], 'PASS')
        self.assertEqual(res['expected_count'], 120)

    def test_missing_and_empty_frames_fail(self):
        d = self.make([f for f in range(0, 120) if f != 57])
        (d / 'frame_0010.png').write_bytes(b'')
        res = am.sequence(d, 'frame_####.png', 0, None, 24, 5, 1)
        self.assertEqual(res['status'], 'FAIL')
        self.assertEqual(res['missing'], [57])
        self.assertEqual(res['empty'], [10])

    def test_count_contradicting_fps_duration_is_a_usage_error(self):
        d = self.make(range(1, 101))
        with self.assertRaisesRegex(ValueError, 'fps x duration'):
            am.sequence(d, 'frame_####.png', 1, 100, 24, 5, 1)

    def test_identical_runs_and_stale_frames_reported(self):
        d = self.make(range(0, 10), content=lambda f: b'same' if 3 <= f <= 6 else f'f{f}'.encode())
        (d / 'frame_0042.png').write_bytes(b'stale from an older range')
        res = am.sequence(d, 'frame_####.png', 0, 10, None, None, 1)
        self.assertEqual(res['identical_runs'], [[3, 6]])
        self.assertEqual(res['outside_range'], [42])
        self.assertEqual(res['status'], 'PASS')  # holds can be intended: reported, not failed

    def test_identical_run_closed_by_missing_frame(self):
        d = self.make([0, 1, 2, 4], content=lambda f: b'same' if f in (1, 2) else f'f{f}'.encode())
        res = am.sequence(d, 'frame_####.png', 0, 5, None, None, 1)
        self.assertEqual(res['identical_runs'], [[1, 2]])
        self.assertEqual(res['missing'], [3])


class SequenceArgumentValidation(unittest.TestCase):
    """Empty ranges, non-positive / non-finite / bool numbers and contradictions are usage errors."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    BAD = [
        dict(count=0), dict(count=-3), dict(count=True), dict(count=2.5),
        dict(count=None, fps=-24.0, duration=5.0), dict(count=None, fps=24.0, duration=0.0),
        dict(count=None, fps=float('nan'), duration=5.0), dict(count=None, fps=24.0, duration=float('inf')),
        dict(count=None, fps=True, duration=5.0), dict(count=None, fps=24.0, duration=None),
        dict(count=None, fps=None, duration=None), dict(count=100, fps=24.0, duration=5.0),
        dict(count=None, fps=24.0, duration=0.1),  # 2.4 frames: not a whole number
        dict(count=10, first=True), dict(count=10, max_run=0), dict(count=10, max_run=True),
    ]

    def test_api_rejects_bad_numbers(self):
        for case in self.BAD:
            with self.subTest(case=case), self.assertRaises(ValueError):
                am.sequence(self.d, 'frame_####.png', case.get('first', 1), case.get('count'),
                            case.get('fps'), case.get('duration'), case.get('max_run', 1))

    def test_cli_rejects_bad_numbers_with_exit_2(self):
        for extra in (['--count', '0'], ['--fps', '-24', '--duration', '5'], ['--fps', '24', '--duration', '0'],
                      ['--fps', 'nan', '--duration', '5'], ['--fps', '24'], ['--count', '100', '--fps', '24',
                      '--duration', '5'], ['--count', '5', '--max-identical-run', '0']):
            with self.subTest(extra=extra):
                r = run('sequence', '--dir', self.d, '--pattern', 'frame_####.png', *extra)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertEqual(json.loads(r.stderr)['status'], 'ERROR')
                self.assertEqual(r.stdout, '')


class SequencePadding(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name)

    def test_stale_unpadded_file_cannot_mask_empty_frame(self):
        (self.d / 'frame_1.png').write_bytes(b'old stale render')
        (self.d / 'frame_0001.png').write_bytes(b'')
        res = am.sequence(self.d, 'frame_####.png', 1, 1, None, None, 1)
        self.assertEqual(res['status'], 'FAIL')
        self.assertEqual(res['empty'], [1])
        self.assertEqual(res['collisions'], {'1': ['frame_0001.png', 'frame_1.png']})

    def test_wrong_padding_alone_is_not_a_frame(self):
        (self.d / 'frame_1.png').write_bytes(b'pixels')
        res = am.sequence(self.d, 'frame_####.png', 1, 1, None, None, 1)
        self.assertEqual(res['status'], 'FAIL')
        self.assertEqual(res['missing'], [1])
        self.assertEqual(res['bad_padding'], ['frame_1.png'])

    def test_overflow_beyond_padding_is_accepted(self):
        for f in (98, 99, 100, 101):
            (self.d / f'shot_{f:02d}.exr').write_bytes(f'f{f}'.encode())
        res = am.sequence(self.d, 'shot_##.exr', 98, 4, None, None, 1)
        self.assertEqual(res['status'], 'PASS', res)
        (self.d / 'shot_0100.exr').write_bytes(b'zero padded overflow is not what Blender writes')
        res = am.sequence(self.d, 'shot_##.exr', 98, 4, None, None, 1)
        self.assertEqual(res['status'], 'FAIL')
        self.assertIn('100', res['collisions'])

    def test_result_does_not_depend_on_directory_order(self):
        names = ['frame_0001.png', 'frame_1.png', 'frame_0002.png', 'frame_002.png', 'frame_0003.png']
        for i, n in enumerate(names):
            (self.d / n).write_bytes(b'' if n == 'frame_0002.png' else f'{i}'.encode())
        listing = sorted(self.d.iterdir())
        results = []
        for order in (listing, list(reversed(listing))):
            with mock.patch.object(Path, 'iterdir', lambda self, order=order: iter(order)):
                results.append(am.sequence(self.d, 'frame_####.png', 1, 3, None, None, 1))
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[0]['empty'], [2])
        self.assertEqual(results[0]['status'], 'FAIL')


class ManifestPathSafety(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.root = base / 'root'
        self.root.mkdir()
        (self.root / 'ok.bin').write_bytes(b'approved')
        self.outside = base / 'outside.bin'
        self.outside.write_bytes(b'not part of the approval')

    def write_manifest(self, payload):
        man = self.root.parent / 'manifest.json'
        man.write_text(json.dumps(payload), encoding='utf-8')
        return man

    def entry(self, path, target):
        return {'path': path, 'sha256': am.sha256(target)}

    def assertUsageError(self, man):
        with self.assertRaises(ValueError):
            am.verify(man, self.root)
        r = run('verify', '--manifest', man, '--root', self.root)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stderr)['status'], 'ERROR')
        self.assertNotIn('Traceback', r.stderr)

    def test_absolute_path_outside_root_is_rejected(self):
        self.assertUsageError(self.write_manifest({'files': [self.entry(str(self.outside), self.outside)]}))

    def test_parent_traversal_is_rejected(self):
        self.assertUsageError(self.write_manifest({'files': [self.entry('../outside.bin', self.outside)]}))

    def test_symlink_escaping_root_is_rejected(self):
        link = self.root / 'link.bin'
        try:
            link.symlink_to(self.outside)
        except (OSError, NotImplementedError):
            self.skipTest('symlinks not permitted on this host')
        self.assertUsageError(self.write_manifest({'files': [self.entry('link.bin', self.outside)]}))

    @unittest.skipUnless(sys.platform == 'win32', 'directory junctions are a Windows feature')
    def test_junction_escaping_root_is_rejected(self):
        import _winapi
        outside_dir = self.root.parent / 'outside_dir'
        outside_dir.mkdir()
        (outside_dir / 'x.bin').write_bytes(b'outside')
        _winapi.CreateJunction(str(outside_dir), str(self.root / 'junction'))
        self.assertUsageError(self.write_manifest({'files': [self.entry('junction/x.bin', outside_dir / 'x.bin')]}))
        self.assertTrue((outside_dir / 'x.bin').is_file())

    def test_malformed_manifests_are_usage_errors(self):
        good = self.entry('ok.bin', self.root / 'ok.bin')
        for payload in ([], 'x', {'files': 'ok.bin'}, {'files': [{'path': 'ok.bin'}]},
                        {'files': [{'sha256': good['sha256']}]}, {'files': [['ok.bin', good['sha256']]]},
                        {'files': [{'path': 'ok.bin', 'sha256': 'abc'}]}, {'files': [{'path': 5, 'sha256': good['sha256']}]}):
            with self.subTest(payload=payload):
                self.assertUsageError(self.write_manifest(payload))

    def test_valid_manifest_still_passes(self):
        man = self.write_manifest({'files': [self.entry('ok.bin', self.root / 'ok.bin')]})
        self.assertEqual(am.verify(man, self.root)['status'], 'PASS')
        self.assertTrue(self.outside.is_file())  # nothing outside the root was touched


if __name__ == '__main__':
    unittest.main()
