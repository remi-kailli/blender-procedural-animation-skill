"""Behaviour of gpu_lock.py: taken, refused, always released. Uses small Python commands, never a GPU."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from _helpers import PILOT

SCRIPT = PILOT / 'scripts' / 'gpu_lock.py'


class GpuLock(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.lock = self.root / 'gpu.lock'

    def run_locked(self, code, *options, wait='0.2'):
        return subprocess.run([sys.executable, '-B', str(SCRIPT), 'run', '--lock', str(self.lock), '--role', 'test', '--wait', wait,
                               *options, '--', sys.executable, '-c', code], capture_output=True, text=True, timeout=60)

    def hold(self, pid, role='other'):
        self.lock.write_text(json.dumps({'role': role, 'pid': pid, 'since': 'earlier'}), encoding='utf-8')

    def dead_pid(self):
        child = subprocess.Popen([sys.executable, '-c', 'pass'])
        child.wait()
        return child.pid

    def test_lock_is_held_during_the_command_and_released_after(self):
        r = self.run_locked(f'import json; print("ROLE", json.load(open({str(self.lock)!r}))["role"])')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('ROLE test', r.stdout)
        self.assertFalse(self.lock.exists())

    def test_failing_command_returns_its_code_and_releases(self):
        r = self.run_locked('raise SystemExit(7)')
        self.assertEqual(r.returncode, 7, r.stdout + r.stderr)
        self.assertFalse(self.lock.exists())

    def test_command_that_does_not_exist_releases(self):
        r = subprocess.run([sys.executable, '-B', str(SCRIPT), 'run', '--lock', str(self.lock), '--', str(self.root / 'no-such-program')],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 127, r.stdout + r.stderr)
        self.assertFalse(self.lock.exists())

    def test_busy_lock_is_refused_and_left_alone(self):
        self.hold(os.getpid())
        marker = self.root / 'ran'
        r = self.run_locked(f'open({str(marker)!r}, "w").close()')
        self.assertEqual(r.returncode, 75, r.stdout + r.stderr)
        self.assertIn('held by other', r.stdout)
        self.assertFalse(marker.exists())
        self.assertEqual(json.loads(self.lock.read_text(encoding='utf-8'))['pid'], os.getpid())

    def test_lock_of_a_dead_process_is_taken_over(self):
        self.hold(self.dead_pid(), 'crashed')
        r = self.run_locked('print("RAN")')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('STALE lock of crashed', r.stdout)
        self.assertIn('RAN', r.stdout)
        self.assertFalse(self.lock.exists())

    def test_timeout_stops_the_whole_command_tree_and_releases(self):
        beat = self.root / 'beat'
        inner = f'import time\nwhile True:\n    open({str(beat)!r}, "a").write("x"); time.sleep(.05)'
        r = self.run_locked(f'import subprocess, sys; subprocess.run([sys.executable, "-c", {inner!r}])', '--timeout', '3')
        self.assertEqual(r.returncode, 124, r.stdout + r.stderr)
        self.assertFalse(self.lock.exists())
        self.assertTrue(beat.exists(), 'the grandchild never started')
        time.sleep(.3)
        size = beat.stat().st_size
        time.sleep(.6)
        self.assertEqual(beat.stat().st_size, size, 'a process of the command survived the timeout')


if __name__ == '__main__':
    unittest.main()
