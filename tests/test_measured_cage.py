"""Behaviour of cage_kit.py and sheet_measure.py. Skipped when numpy, scipy or pillow is missing."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from _helpers import SKILLS, load_script

SCRIPTS = SKILLS / 'three-d-modeling' / 'scripts'
try:
    import numpy as np
    from PIL import Image, ImageDraw
    kit = load_script(SCRIPTS / 'cage_kit.py')
    sheet = load_script(SCRIPTS / 'sheet_measure.py')
except ImportError as missing:
    raise unittest.SkipTest(f'optional dependency: {missing}')

CUBE = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
CUBE_F = kit.quads([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])


def tube(n=8, rows=3):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    X = np.concatenate([np.c_[np.cos(t), np.sin(t), np.full(n, z)] for z in range(rows)])
    F = [[r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i] for r in range(rows - 1) for i in range(n)]
    return X, kit.quads(F)


class Topology(unittest.TestCase):
    def test_subdivision_of_a_cube_is_closed_and_affine(self):
        M, F, _ = kit.subdivide(CUBE_F, 8, 2)
        self.assertEqual(len(F), 96)
        self.assertEqual(len(kit.border(F, M.shape[0])), 0)
        np.testing.assert_allclose(np.asarray(M.sum(1)).ravel(), 1)
        self.assertLess(np.abs(M @ CUBE).max(), 1)

    def test_corner_of_a_cube_follows_the_catmull_clark_rule(self):
        M, _, _ = kit.subdivide(CUBE_F, 8, 1)
        np.testing.assert_allclose((M @ CUBE)[7], [5 / 9] * 3)

    def test_triangles_become_quads(self):
        _, F, _ = kit.subdivide(kit.quads([[0, 1, 2], [0, 2, 3]]), 4, 1)
        self.assertEqual(len(F), 6)
        self.assertTrue((F >= 0).all())

    def test_tag_reaches_only_points_whose_parents_all_have_it(self):
        _, F, tags = kit.subdivide(CUBE_F, 8, 1, dict(top=CUBE[:, 2] > 0))
        self.assertEqual(int(tags['top'].sum()), 4 + 1 + 4)

    def test_orient_repairs_winding_and_refuses_bad_meshes(self):
        F = CUBE_F.copy()
        F[2] = F[2][::-1]
        self.assertEqual(len(kit.flipped(CUBE, kit.orient(F), center=[0, 0, 0])), 0)
        with self.assertRaises(ValueError):
            kit.orient([[0, 1, 2], [3, 4, 5]])
        with self.assertRaises(ValueError):
            kit.orient([[0, 1, 2], [0, 1, 3], [0, 1, 4]])

    def test_bridge_of_unequal_loops_leaves_no_hole(self):
        X, F = tube(8, 2)
        G = kit.bridge(np.r_[F, kit.quads([[16 + i, 16 + (i + 1) % 11, 27 + (i + 1) % 11, 27 + i] for i in range(11)])],
                       list(range(8, 16)), list(range(16, 27)))
        self.assertEqual([len(loop) for loop in kit.border_loops(G, 38)], [8, 11])

    def test_extended_loop_reaches_its_target_without_folding(self):
        X, F = tube()
        loop = [q for q in kit.border_loops(F, len(X)) if X[q[0], 2] == 2][0]
        Y, G = kit.extend_loop(X, F, loop, X[loop] * [.5, .5, 1] + [0, 0, 1], 5)
        self.assertAlmostEqual(Y[:, 2].max(), 3)
        c = Y[G].mean(1) * [1, 1, 0]
        m = kit.face_vectors(Y, G)[0]
        self.assertEqual(len(set(np.sign((m * c).sum(1)))), 1)


class Surface(unittest.TestCase):
    def test_gradient_matches_the_exact_one(self):
        X = np.random.default_rng(0).normal(size=(50, 3)) + 3
        v, g = kit.gradient(lambda P: np.linalg.norm(P, axis=1) - 1, X, 1e-4)
        np.testing.assert_allclose(g, X / np.linalg.norm(X, axis=1)[:, None], atol=1e-4)      # first order in the step
        np.testing.assert_allclose(v, np.linalg.norm(X, axis=1) - 1, atol=1e-6)

    def test_flipped_finds_a_reversed_face(self):
        F = CUBE_F.copy()
        F[3] = F[3][::-1]
        self.assertEqual(kit.flipped(CUBE, F, center=[0, 0, 0]).tolist(), [3])

    def test_fair_removes_noise_and_keeps_pinned_points(self):
        M, F, _ = kit.subdivide(CUBE_F, 8, 3)
        X = M @ CUBE
        rough = X + np.random.default_rng(1).normal(scale=.02, size=X.shape)
        Y = kit.fair(rough, F, 5., pinned=[0, 1])
        W = kit.neighbours(F, len(X))
        bend = lambda P: np.linalg.norm(W @ P - P, axis=1).mean()
        self.assertLess(bend(Y), bend(rough) * .5)
        np.testing.assert_allclose(Y[:2], rough[:2])

    def test_deformer_keeps_handles_and_spreads_smoothly(self):
        X, F = tube(12, 9)
        low, top = np.arange(12), np.arange(96, 108)
        d = kit.Deformer(F, len(X), np.r_[top, low])
        move = np.zeros((24, 3))
        move[np.isin(d.handles, top), 2] = 1
        D = d(move)
        np.testing.assert_allclose(D[top], [[0, 0, 1]] * 12)
        np.testing.assert_allclose(D[low], 0)
        self.assertTrue((np.diff(D[::12, 2]) > 0).all())

    def test_penetration_is_a_depth_inside_and_zero_outside(self):
        M, F, _ = kit.subdivide(CUBE_F, 8, 4)
        X = M @ CUBE
        r = np.linalg.norm(X, axis=1).min()
        d = kit.penetration(np.array([[r - .1, 0, 0], [3., 0, 0]]), X, F)
        self.assertGreater(d[0], .05)
        self.assertEqual(d[1], 0)

    def test_pose_report_sees_stretching(self):
        X, F = tube()
        self.assertEqual(kit.pose_report(X, X, F)['stretched'], 0)
        self.assertGreater(kit.pose_report(X, X * [1, 1, 3], F)['stretched'], .9)

    def test_demo_head_is_clean(self):
        h = kit.demo_head()
        self.assertEqual(len(kit.flipped(h['cage'], h['cage_faces'], center=h['center'])), 0)
        X, F, _ = kit.mirror(h['V'], h['F'], h['mid'])
        self.assertEqual(len(kit.border(F, len(X))), 0)
        self.assertEqual(len(kit.flipped(X, F, center=h['center'])), 0)
        self.assertLessEqual(int((h['cage_faces'][:, 3] < 0).sum()), 1)


class Measuring(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cfg = {'sheet': 'sheet.png', 'unit': 100, 'views': {'front': [0, 0, 200, 200]}, 'axis': {'front': 100},
                    'colors': {'skin': {'rgb': [240, 220, 200], 'tol': 15, 'shade': .5}, 'dark': {'rgb': [20, 20, 20], 'tol': 20}},
                    'items': [{'name': 'mask', 'color': 'skin', 'fill': True, 'views': ['front'], 'rows': [100]},
                              {'name': 'eye', 'color': 'dark', 'box': {'front': [40, 40, 100, 100]}, 'skip': ['height']}]}
        self.draw('sheet.png', 50, shadow=True)

    def draw(self, name, left, eye=True, shadow=False):
        I = Image.new('RGB', (200, 200), 'white')
        d = ImageDraw.Draw(I)
        d.rectangle([left, 30, 150, 170], fill=(240, 220, 200))
        if shadow:
            d.rectangle([left, 140, 150, 170], fill=(168, 154, 140))
        if eye:
            d.rectangle([70, 60, 79, 69], fill=(20, 20, 20))
        I.save(self.root / name)
        return str(self.root / name)

    def run_tool(self, *args):
        (self.root / 'sheet.json').write_text(json.dumps(self.cfg), encoding='utf-8')
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = sheet.main([args[0], str(self.root / 'sheet.json'), *args[1:]])
        return code, out.getvalue()

    def test_gap_is_in_percent_of_the_unit_and_shadow_is_not_an_edge(self):
        rows, _ = sheet.compare(self.cfg, sheet.load(self.root / 'sheet.png'), sheet.load(self.draw('render.png', 40)))
        gaps = {r[2:]: r[0] for r in rows}
        self.assertAlmostEqual(gaps['mask', 'width'], 10)
        self.assertAlmostEqual(gaps['mask', 'left at y100'], -10)
        self.assertAlmostEqual(gaps['mask', 'bottom'], 0)

    def test_what_is_not_measured_is_always_listed(self):
        code, out = self.run_tool('compare', self.draw('render.png', 50))
        self.assertEqual(code, 0)
        self.assertIn('NOT MEASURED (1)', out)
        self.assertIn('eye height - skipped in the config', out)
        _, out = self.run_tool('compare', self.draw('blind.png', 50, eye=False))
        self.assertIn('eye x - not found on the render', out)

    def test_render_with_another_layout_is_refused(self):
        Image.new('RGB', (100, 100)).save(self.root / 'small.png')
        self.assertEqual(self.run_tool('compare', str(self.root / 'small.png'))[0], 2)

    def landmarks(self, wrong=0):
        t, out = np.radians(30), {}
        for k, (x, depth, y) in enumerate([(30, 10, 5), (20, -40, 60), (60, 5, 90), (0, -50, 30), (45, 70, 40)]):
            q = 500 + x * np.cos(t) + depth * np.sin(t)
            out[f'p{k}'] = {'front': [100 + x, y], 'side': [300 + depth, y], 'quarter': [q + (wrong if k == 2 else 0), y]}
        return out

    def test_agreement_recovers_the_angle_and_names_the_wrong_landmark(self):
        self.cfg['landmarks'] = self.landmarks()
        angle, rows = sheet.agree(self.cfg)
        self.assertAlmostEqual(angle, 30, delta=.2)
        self.assertLess(max(abs(r[2]) for r in rows), .3)
        self.cfg['landmarks'] = self.landmarks(12)
        angle, rows = sheet.agree(self.cfg)
        self.assertAlmostEqual(angle, 30, delta=1)
        self.assertEqual(max(rows, key=lambda r: abs(r[2]))[0], 'p2')

    def test_too_few_landmarks_is_not_reported_as_an_agreement(self):
        self.cfg['landmarks'] = dict(list(self.landmarks().items())[:3])
        self.assertIn('NOT CHECKED', self.run_tool('agree')[1])


if __name__ == '__main__':
    unittest.main()
