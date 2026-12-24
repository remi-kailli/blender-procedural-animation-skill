"""Timeline maths of film_timeline.py: validation, speed integral, shutter, staleness hashes (stdlib only)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import PILOT, load_script

SCRIPT = PILOT / 'scripts' / 'film_timeline.py'
ft = load_script(SCRIPT)


class TimelineCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def film(self, *shots, **common):
        path = self.root / 'film.json'
        path.write_text(json.dumps(dict({'fps': 24, 'shots': list(shots)}, **common)), encoding='utf-8')
        return ft.Timeline(str(path))


class Mapping(TimelineCase):
    def test_real_time_shot_restarts_its_local_clock(self):
        t = self.film({'id': 'a', 'start': 1, 'end': 24}, {'id': 'b', 'start': 25, 'end': 36, 'local_start': 101})
        self.assertEqual((t.start, t.end, t.count), (1, 36, 36))
        self.assertAlmostEqual(t.local(24), 24)
        self.assertEqual(t.shot_at(25)['id'], 'b')
        self.assertAlmostEqual(t.local(25), 101)
        self.assertAlmostEqual(t.local(36), 112)
        with self.assertRaises(ValueError):
            t.shot_at(40)

    def test_local_time_is_the_exact_integral_of_the_speed(self):
        t = self.film({'id': 'a', 'start': 1, 'end': 30, 'speed': [[5, 2.0], [15, 0.25], [25, 1.0]]})
        steps = 200
        for end in (3, 9.5, 15, 21, 30):
            h = (end - 1) / (steps * 10)
            total = sum(t.speed(1 + (i + .5) * h, 'a') for i in range(steps * 10)) * h
            self.assertAlmostEqual(t.local(end, 'a'), 1 + total, places=3)

    def test_speed_is_continuous_and_held_outside_the_keys(self):
        t = self.film({'id': 'a', 'start': 1, 'end': 30, 'speed': [[5, 2.0], [15, 0.5]]})
        self.assertEqual(t.speed(1), 2.0)
        self.assertEqual(t.speed(30), 0.5)
        self.assertAlmostEqual(t.speed(10), 1.25)
        for key in (5, 15):
            self.assertAlmostEqual(t.speed(key - 1e-4), t.speed(key + 1e-4), places=5)

    def test_shutter_override_on_a_few_frames(self):
        t = self.film({'id': 'a', 'start': 1, 'end': 9, 'shutter_frames': {'4-5': 0.25, '7': 0.1}},
                      {'id': 'b', 'start': 10, 'end': 12}, shutter=0.5)
        self.assertEqual([t.shutter_at(f) for f in (3, 4, 5, 6, 7, 11)], [0.5, 0.25, 0.25, 0.5, 0.1, 0.5])
        self.assertEqual(t.shutter_at(4, 'a'), 0.25)
        for span in ('8-12', '5-4', 'x'):
            with self.subTest(span), self.assertRaises(ValueError):
                self.film({'id': 'a', 'start': 1, 'end': 9, 'shutter_frames': {span: 0.2}})

    def test_split_and_shutter_follow_the_speed(self):
        t = self.film({'id': 'a', 'start': 1, 'end': 9, 'speed': [[1, 0.5]]}, shutter=0.5)
        self.assertEqual(t.split(1), (1, 0.0))
        frame, sub = t.split(2)
        self.assertEqual(frame, 1)
        self.assertAlmostEqual(sub, 0.5)
        self.assertAlmostEqual(t.shutter_at(2), 0.25)

    def test_local_times_listed_frame_by_frame(self):
        t = self.film({'id': 'a', 'start': 1, 'end': 4, 'local': [1, 1.5, 3, 4]})
        self.assertEqual([t.local(f) for f in range(1, 5)], [1, 1.5, 3, 4])
        self.assertAlmostEqual(t.local(2.5), 2.25)
        self.assertAlmostEqual(t.speed(2), 1.5)


class Validation(TimelineCase):
    def refused(self, message, *shots, **common):
        with self.assertRaisesRegex(ValueError, message):
            self.film(*shots, **common)

    def test_broken_edits_are_refused(self):
        a = {'id': 'a', 'start': 1, 'end': 10}
        self.refused('gap or overlap', a, {'id': 'b', 'start': 12, 'end': 20})
        self.refused('gap or overlap', a, {'id': 'b', 'start': 10, 'end': 20})
        self.refused('duplicate shot id', a, {'id': 'a', 'start': 11, 'end': 20})
        self.refused('end before start', {'id': 'a', 'start': 5, 'end': 4})
        self.refused('must increase', dict(a, speed=[[5, 1], [5, 2]]))
        self.refused('one value per frame', dict(a, local=[1, 2]))
        self.refused('format must be', a, format='JPEG')

    def test_zero_speed_needs_a_declared_freeze(self):
        shot = {'id': 'a', 'start': 1, 'end': 4, 'speed': [[1, 0]]}
        self.refused('declare freeze', shot)
        t = self.film(dict(shot, freeze=True))
        self.assertEqual(t.local(4), t.local(1))


class Staleness(TimelineCase):
    def test_editing_one_shot_does_not_make_another_stale(self):
        a, b = {'id': 'a', 'start': 1, 'end': 4}, {'id': 'b', 'start': 5, 'end': 8}
        old = self.film(a, b)
        new = self.film(a, dict(b, speed=[[5, 2.0]]))
        self.assertEqual(old.settings('a'), new.settings('a'))
        self.assertNotEqual(old.settings('b'), new.settings('b'))
        self.assertNotEqual(old.settings('a'), self.film(a, b, samples=8).settings('a'))

    def test_dependencies_are_resolved_and_typos_refused(self):
        (self.root / 'tex').mkdir()
        (self.root / 'tex' / 'one.txt').write_text('one', encoding='utf-8')
        shot = {'id': 'a', 'start': 1, 'end': 4}
        found = self.film(dict(shot, depends=['tex/*.txt'])).depends('a')
        self.assertEqual([Path(p).name for p in found], ['one.txt'])
        before = ft.digest(found[0])
        (self.root / 'tex' / 'one.txt').write_text('two', encoding='utf-8')
        self.assertNotEqual(before, ft.digest(found[0]))
        with self.assertRaisesRegex(ValueError, 'matches no file'):
            self.film(shot, depends=['tex/*.missing']).depends('a')


class CommandLine(TimelineCase):
    def test_prints_the_shot_table(self):
        self.film({'id': 'opening', 'start': 1, 'end': 12})
        r = subprocess.run([sys.executable, '-B', str(SCRIPT), str(self.root / 'film.json')], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('opening', r.stdout)
        self.assertIn('12 frames, 0.50 s', r.stdout)


if __name__ == '__main__':
    unittest.main()
