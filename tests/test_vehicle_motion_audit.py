import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import PILOT, load_script

SCRIPT = PILOT / 'scripts' / 'vehicle_motion_audit.py'
vma = load_script(SCRIPT)
R = 0.33
WHEELS = [{'id': 'FL', 'offset': [1.4, 0.8], 'radius_m': R, 'steers': True, 'spokes': 5},
          {'id': 'FR', 'offset': [1.4, -0.8], 'radius_m': R, 'steers': True},
          {'id': 'RL', 'offset': [-1.4, 0.8], 'radius_m': R},
          {'id': 'RR', 'offset': [-1.4, -0.8], 'radius_m': R}]


def simulate(n=48, fps=24.0, speed=lambda t: 5.0, steer=lambda t: 0.0, wheelbase=2.8,
             spin_scale=1.0, slide=None, radius_used=R):
    """Kinematic bicycle model about the rear axle; per-wheel spin integrated from true wheel travel."""
    x = y = yaw = 0.0
    spins = {w['id']: 0.0 for w in WHEELS}
    frames = []
    dt = 1.0 / fps
    prev = None
    for i in range(n):
        t = i * dt
        d = steer(t)
        # body origin sits mid-wheelbase; we integrate the rear axle then offset
        frames.append({'f': i, 'x': x + math.cos(yaw) * 1.4, 'y': y + math.sin(yaw) * 1.4, 'yaw': yaw,
                       'steer': d, 'spin': dict(spins)})
        v = speed(t)
        lateral = slide(t) if slide else 0.0
        yaw_rate = v * math.tan(d) / wheelbase
        nyaw = yaw + yaw_rate * dt
        mid = yaw + yaw_rate * dt / 2
        x += (v * math.cos(mid) - lateral * math.sin(mid)) * dt
        y += (v * math.sin(mid) + lateral * math.cos(mid)) * dt
        # advance spins from the next wheel centre positions (exact rolling)
        nxt = {'x': x + math.cos(nyaw) * 1.4, 'y': y + math.sin(nyaw) * 1.4, 'yaw': nyaw}
        cur = frames[-1]
        for w in WHEELS:
            pa = vma._wheel_pos(cur, w['offset'])
            pb = vma._wheel_pos(nxt, w['offset'])
            h = (cur['yaw'] + nyaw) / 2 + (d if w.get('steers') else 0.0)
            fwd = (pb[0] - pa[0]) * math.cos(h) + (pb[1] - pa[1]) * math.sin(h)
            spins[w['id']] += spin_scale * fwd / radius_used
        yaw = nyaw
    return {'fps': fps, 'wheelbase_m': wheelbase, 'wheels': WHEELS, 'frames': frames}


class Rolling(unittest.TestCase):
    def test_straight_correct_roll_passes(self):
        res = vma.audit(simulate())
        self.assertEqual(res['status'], 'PASS', res['failures'])

    def test_wrong_radius_fails_roll(self):
        res = vma.audit(simulate(radius_used=0.30))  # spin computed with the free radius, not the rolling one
        self.assertEqual(res['status'], 'FAIL')
        self.assertIn('roll', res['failures'])

    def test_reversed_spin_sign_is_named(self):
        res = vma.audit(simulate(spin_scale=-1.0))
        self.assertTrue(any(f.get('hint') == 'spin sign opposite to travel' for f in res['failures']['roll']))

    def test_smooth_steering_turn_passes(self):
        res = vma.audit(simulate(steer=lambda t: 0.12 * min(1.0, t)))
        self.assertNotIn('steering', res['failures'])
        self.assertNotIn('roll', res['failures'])


class Sliding(unittest.TestCase):
    def test_undeclared_lateral_slide_fails(self):
        res = vma.audit(simulate(slide=lambda t: 1.5 if t > 0.5 else 0.0))
        self.assertIn('slip', res['failures'])

    def test_declared_drift_is_reported_not_failed(self):
        data = simulate(slide=lambda t: 1.5 if t > 0.5 else 0.0)
        data['declared_slides'] = [[12, 47]]
        res = vma.audit(data)
        self.assertNotIn('slip', res['failures'])
        self.assertTrue(res['declared_slide_samples'])

    def test_yaw_without_steering_fails(self):
        data = simulate()
        for fr in data['frames']:
            fr['yaw'] += 0.02 * fr['f']  # body rotates but wheels stay straight
        res = vma.audit(data)
        self.assertIn('steering', res['failures'])


class TimingArtifacts(unittest.TestCase):
    def test_position_jump_flags_acceleration(self):
        data = simulate()
        for fr in data['frames'][24:]:
            fr['x'] += 0.5  # teleport at a segment junction
        res = vma.audit(data)
        self.assertIn('accel', res['failures'])

    def test_spoke_strobing_warning(self):
        # 5 spokes, spin per frame exactly one spoke pitch: the wheel looks frozen
        pitch = 2 * math.pi / 5
        speed = pitch * R * 24.0
        res = vma.audit(simulate(speed=lambda t: speed))
        self.assertTrue(any('FL' in w for w in res['warnings']))


class Cli(unittest.TestCase):
    def test_cli_report_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            track = Path(tmp) / 'track.json'
            track.write_text(json.dumps(simulate()), encoding='utf-8')
            report = Path(tmp) / 'report.json'
            r = subprocess.run([sys.executable, str(SCRIPT), str(track), '--report', str(report)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(report.is_file())
            r2 = subprocess.run([sys.executable, str(SCRIPT), str(track), '--report', str(report)],
                                capture_output=True, text=True)
            self.assertEqual(r2.returncode, 2)



def frozen_spin_track(fps=24.0, spin=0.0):
    """Body moves 0.5 m per frame along +X while the recorded spin never changes."""
    frames = [{'f': f, 'x': 0.5 * f, 'y': 0.0, 'yaw': 0.0, 'steer': 0.0, 'spin': {'w': spin}} for f in range(1, 11)]
    return {'fps': fps, 'wheels': [{'id': 'w', 'radius_m': 0.3, 'offset': [1.0, 0.7]}], 'frames': frames}


class InputValidation(unittest.TestCase):
    """Non-finite, bool or malformed numbers must never turn a failing track into a PASS."""

    def test_frozen_spin_fails_as_baseline(self):
        self.assertEqual(vma.audit(frozen_spin_track())['status'], 'FAIL')

    def bad_tracks(self):
        nan, inf = float('nan'), float('inf')
        cases = {}
        cases['fps_nan'] = frozen_spin_track(fps=nan)
        cases['fps_inf'] = frozen_spin_track(fps=inf)
        cases['fps_bool'] = frozen_spin_track(fps=True)
        cases['spin_nan'] = frozen_spin_track(spin=nan)
        t = frozen_spin_track(); t['frames'][3]['x'] = nan; cases['x_nan'] = t
        t = frozen_spin_track(); t['frames'][3]['yaw'] = inf; cases['yaw_inf'] = t
        t = frozen_spin_track(); t['frames'][3]['steer'] = nan; cases['steer_nan'] = t
        t = frozen_spin_track(); t['frames'][3]['steer'] = {'w': nan}; cases['steer_dict_nan'] = t
        t = frozen_spin_track(); t['frames'][3]['f'] = nan; cases['frame_nan'] = t
        t = frozen_spin_track(); t['frames'][3]['f'] = True; cases['frame_bool'] = t
        t = frozen_spin_track(); t['wheels'][0]['radius_m'] = nan; cases['radius_nan'] = t
        t = frozen_spin_track(); t['wheels'][0]['radius_m'] = 0; cases['radius_zero'] = t
        t = frozen_spin_track(); t['wheels'][0]['offset'] = [nan, 0.7]; cases['offset_nan'] = t
        t = frozen_spin_track(); t['wheels'][0]['offset'] = [1.0]; cases['offset_short'] = t
        t = frozen_spin_track(); t['wheels'][0]['spokes'] = True; cases['spokes_bool'] = t
        t = frozen_spin_track(); t['wheelbase_m'] = nan; cases['wheelbase_nan'] = t
        t = frozen_spin_track(); t['tolerances'] = {'roll_slip_ratio': nan}; cases['tol_nan'] = t
        t = frozen_spin_track(); t['tolerances'] = {'roll_slip_ratio': -1}; cases['tol_negative'] = t
        t = frozen_spin_track(); t['tolerances'] = {'roll_slip_ratio': True}; cases['tol_bool'] = t
        t = frozen_spin_track(); t['tolerances'] = {'rol_slip_ratio': 0.1}; cases['tol_unknown_key'] = t
        t = frozen_spin_track(); t['declared_slides'] = [[5, nan]]; cases['slide_nan'] = t
        t = frozen_spin_track(); t['frames'][3]['spin'] = {}; cases['spin_missing_wheel'] = t
        t = frozen_spin_track(); t['wheels'] = []; cases['no_wheels'] = t
        t = frozen_spin_track(); t['frames'] = 'x'; cases['frames_not_list'] = t
        cases['not_object'] = []
        return cases

    def test_api_rejects_invalid_numbers(self):
        for name, data in self.bad_tracks().items():
            with self.subTest(name), self.assertRaises(ValueError):
                vma.audit(data)

    def test_cli_rejects_nan_literals_with_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, data in self.bad_tracks().items():
                track = Path(tmp) / f'{name}.json'
                track.write_text(json.dumps(data), encoding='utf-8')  # json.dumps writes NaN / Infinity literals
                with self.subTest(name):
                    r = subprocess.run([sys.executable, str(SCRIPT), str(track)], capture_output=True, text=True)
                    self.assertEqual(r.returncode, 2, r.stdout[-500:] + r.stderr)
                    self.assertEqual(json.loads(r.stderr)['status'], 'ERROR')


if __name__ == '__main__':
    unittest.main()
