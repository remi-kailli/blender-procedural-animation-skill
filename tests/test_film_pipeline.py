"""Refusals of the film scripts, without Blender or a GPU.

encode_film.py is run on dummy frames: it must refuse before any encoding. assemble_shot.py and
render_frames.py run against a minimal stand-in for `bpy`: only the refusals that come before any scene
work are covered. Real assembly and rendering need Blender and are not tested here.
"""
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

from _helpers import PILOT, load_script

SCRIPTS = PILOT / 'scripts'
FRAMES = range(1, 9)
FAKE_BPY = """
import json, os
from types import SimpleNamespace as N
class Scene(dict):
    render = N(engine='NONE')
context = N(scene=Scene(json.loads(os.environ['FAKE_SCENE'])))
data = N(filepath='')
"""


def png(width=64, height=36, value=90):
    def chunk(tag, body):
        return struct.pack('>I', len(body)) + tag + body + struct.pack('>I', zlib.crc32(tag + body))
    rows = b''.join(b'\0' + b''.join(bytes((value, (x * 3) % 256, (y * 5) % 256)) for x in range(width)) for y in range(height))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


class FilmCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.film = self.root / 'film.json'
        self.film.write_text(json.dumps({'fps': 24, 'modules': ['roles/look.py'], 'shots': [
            {'id': 's1', 'start': 1, 'end': 4}, {'id': 's2', 'start': 5, 'end': 8}]}), encoding='utf-8')

    def run_script(self, name, *args, **env):
        return subprocess.run([sys.executable, '-B', str(SCRIPTS / name), *map(str, args)], capture_output=True, text=True,
                              env=dict(os.environ, **env), timeout=120)


class Encode(FilmCase):
    def setUp(self):
        super().setUp()
        self.frames = self.root / 'frames'
        self.frames.mkdir()
        for f in FRAMES:
            (self.frames / f'f_{f:04d}.png').write_bytes(png(value=f * 20))
        self.records = {s: {str(f): {'build': s, 'samples': 16, 'percent': 100, 'draft': False} for f in r}
                        for s, r in (('s1', range(1, 5)), ('s2', range(5, 9)))}
        self.save()

    def save(self):
        for shot, record in self.records.items():
            (self.frames / f'render_{shot}.json').write_text(json.dumps(record), encoding='utf-8')

    def encode(self, *options, folder=None):
        return self.run_script('encode_film.py', self.film, folder or self.frames, self.root / 'out' / 'film', *options)

    def assertRefused(self, message, *options, **kw):
        self.save()
        r = self.encode(*options, **kw)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn(message, r.stderr)
        self.assertEqual(list((self.root / 'out').glob('*')), [], 'refused, yet something was written')

    def test_missing_or_truncated_frames(self):
        (self.frames / 'f_0003.png').unlink()
        (self.frames / 'f_0006.png').write_bytes(b'')
        self.assertRefused('MISSING FRAMES: 3 (shot s1), 6 (shot s2)')

    def test_frame_without_a_render_record(self):
        del self.records['s2']['7']
        self.assertRefused('s2: 1 frames without a render record (first 7)')

    def test_mixed_settings(self):
        self.records['s1']['2']['samples'] = 4
        self.assertRefused('mixed settings')

    def test_frames_from_several_builds(self):
        self.records['s1']['2']['build'] = 'older'
        self.assertRefused('s1: frames from several scene builds')

    def test_draft_and_reduced_frames(self):
        self.records['s1']['1']['draft'] = True
        for record in self.records.values():
            for entry in record.values():
                entry['percent'] = 50
        self.assertRefused('s1: draft frames')
        self.assertRefused('reduced size')

    def test_finished_frame_older_than_its_render(self):
        done = self.root / 'finished'
        done.mkdir()
        for f in FRAMES:
            name = f'f_{f:04d}.png'
            shutil.copy(self.frames / name, done / name)
            os.utime(self.frames / name, (1000, 1000))
            os.utime(done / name, (2000, 2000))
        os.utime(self.frames / 'f_0003.png', (3000, 3000))
        self.assertRefused('s1: finished frames older than their render [3]', '--renders', self.frames, folder=done)

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg not installed')
    def test_valid_frames_give_review_sheets(self):
        r = self.encode('--sheets-only')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sorted(p.name for p in (self.root / 'out').iterdir()), ['film_cuts.png', 'film_sheet.png'])

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'ffmpeg or ffprobe not installed')
    def test_valid_frames_are_encoded_and_counted(self):
        encoders = subprocess.run(['ffmpeg', '-hide_banner', '-encoders'], capture_output=True, text=True).stdout
        if 'libx264' not in encoders:
            self.skipTest('ffmpeg without libx264')
        r = self.encode()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('OK master: 8 frames', r.stdout)
        self.assertIn('OK light: 8 frames', r.stdout)


class BlenderSideRefusals(FilmCase):
    def setUp(self):
        super().setUp()
        (self.root / 'fake').mkdir()
        (self.root / 'fake' / 'bpy.py').write_text(FAKE_BPY, encoding='utf-8')
        self.texture = self.root / 'texture.txt'
        self.texture.write_text('one', encoding='utf-8')
        ft = load_script(SCRIPTS / 'film_timeline.py')
        self.scene = {'film_shot': 's1', 'film_draft': '', 'film_settings': ft.Timeline(str(self.film)).settings('s1'),
                      'film_sources': json.dumps({str(self.texture): ft.digest(str(self.texture))})}

    def assertRefused(self, script, message, *args):
        r = self.run_script(script, '--', self.film, *args, PYTHONPATH=str(self.root / 'fake'), FAKE_SCENE=json.dumps(self.scene))
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn(message, r.stderr)

    def test_render_refuses_a_scene_of_unknown_origin(self):
        self.scene = {}
        self.assertRefused('render_frames.py', 'not built by assemble_shot.py', self.root / 'out')

    def test_render_refuses_a_draft_scene(self):
        self.scene['film_draft'] = 'missing look.py'
        self.assertRefused('render_frames.py', 'DRAFT SCENE REFUSED: missing look.py', self.root / 'out')

    def test_render_refuses_frames_outside_the_shot(self):
        """Also proves that an unchanged scene passes the staleness check, which comes first."""
        self.assertRefused('render_frames.py', 'frames outside shot s1 (1-4): [5]', self.root / 'out', '3-5')

    def test_render_refuses_a_stale_scene(self):
        self.texture.write_text('two', encoding='utf-8')
        self.assertRefused('render_frames.py', 'STALE SCENE REFUSED', self.root / 'out')

    def test_assembly_refuses_a_missing_module_and_an_unknown_shot(self):
        self.assertRefused('assemble_shot.py', 'ASSEMBLY REFUSED, missing modules', 's1', self.root / 's1.blend')
        self.assertRefused('assemble_shot.py', 'unknown shot s9', 's9', self.root / 's9.blend')


class Preflight(FilmCase):
    """The renderer path does not exist, so nothing is launched; only the reporting rules are checked."""

    def preflight(self, *options):
        return self.run_script('preflight.py', '--blender', self.root / 'no-blender', '--need-gb', '0', *options)

    def test_missing_renderer_fails_and_a_written_fallback_is_recorded(self):
        report = self.root / 'report.json'
        r = self.preflight('--fallback', 'render_on_gpu=render on the CPU', '--declare', 'parallel_agents=PASS', '--report', report)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        checks = {k: v['status'] for k, v in json.loads(report.read_text(encoding='utf-8'))['checks'].items()}
        self.assertEqual(checks['render'], 'FAIL')
        self.assertEqual(checks['render_on_gpu'], 'FALLBACK')
        self.assertEqual(checks['parallel_agents'], 'PASS')
        self.assertEqual(checks['image_generation'], 'NOT_TESTED')
        self.assertEqual(checks['gpu_simulation'], 'NOT_TESTED')

    def test_fallback_for_an_unknown_check_is_refused(self):
        r = self.preflight('--fallback', 'unknown=x')
        self.assertEqual(r.returncode, 2)
        self.assertIn('known checks', r.stderr)


if __name__ == '__main__':
    unittest.main()
