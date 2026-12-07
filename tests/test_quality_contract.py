import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import PILOT, load_script

qc = load_script(PILOT / 'scripts' / 'quality_contract.py')
EXAMPLE = json.loads((PILOT / 'templates' / 'quality-contract.example.json').read_text(encoding='utf-8'))


def errors_of(contract):
    return qc.lint(contract)['errors']


class ExampleContract(unittest.TestCase):
    def test_shipped_example_passes(self):
        result = qc.lint(copy.deepcopy(EXAMPLE))
        self.assertEqual(result['status'], 'PASS', result['errors'])

    def test_cli_exit_codes(self):
        script = str(PILOT / 'scripts' / 'quality_contract.py')
        ok = subprocess.run([sys.executable, script, str(PILOT / 'templates' / 'quality-contract.example.json')],
                            capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        bad = subprocess.run([sys.executable, script, str(PILOT / 'SKILL.md')], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)


class AdmissionRules(unittest.TestCase):
    def mutate(self, fn):
        c = copy.deepcopy(EXAMPLE)
        fn(c)
        return errors_of(c)

    def assertFlags(self, errors, needle):
        self.assertTrue(any(needle in e for e in errors), f'{needle!r} not in {errors}')

    def test_uninspected_reference_is_rejected(self):
        errs = self.mutate(lambda c: c['references'][0].__setitem__('inspected', False))
        self.assertFlags(errs, 'not inspected')

    def test_vague_cinematic_criterion_is_rejected(self):
        errs = self.mutate(lambda c: c['criteria'][4].__setitem__('observable', 'cinematic premium look'))
        self.assertFlags(errs, 'vague')

    def test_high_fidelity_needs_detail_scales(self):
        def drop(c):
            c['criteria'] = [x for x in c['criteria'] if not x['axis'].startswith('detail_')]
            for g in c['gates']:
                g['criteria'] = [k for k in g['criteria'] if k not in ('C2', 'C3', 'C4')]
        self.assertFlags(self.mutate(drop), 'two detail scales')

    def test_high_fidelity_needs_lighting_axis(self):
        def drop(c):
            c['criteria'] = [x for x in c['criteria'] if x['axis'] != 'lighting']
            for g in c['gates']:
                g['criteria'] = [k for k in g['criteria'] if k != 'C6']
        self.assertFlags(self.mutate(drop), "axis 'lighting'")

    def test_stylized_contract_may_skip_detail_scales(self):
        def stylize(c):
            c['fidelity'] = 'stylized'
            c['criteria'] = [x for x in c['criteria'] if not x['axis'].startswith('detail_')]
            for g in c['gates']:
                g['criteria'] = [k for k in g['criteria'] if k not in ('C2', 'C3', 'C4')]
        self.assertEqual(self.mutate(stylize), [])


class AssetRules(unittest.TestCase):
    def test_library_asset_needs_licence_and_hash(self):
        c = copy.deepcopy(EXAMPLE)
        del c['assets'][1]['license']
        c['assets'][1]['sha256'] = 'abc'
        errs = errors_of(c)
        self.assertTrue(any('needs license' in e for e in errs))
        self.assertTrue(any('sha256' in e for e in errs))

    def test_unlabelled_proxy_in_high_fidelity(self):
        c = copy.deepcopy(EXAMPLE)
        del c['assets'][2]['replace_before_gate']
        self.assertTrue(any('replace_before_gate' in e for e in errors_of(c)))

    def test_final_pass_with_proxy_remaining(self):
        c = copy.deepcopy(EXAMPLE)
        for g in c['gates']:
            g['status'] = 'PASS'
            g['evidence'] = ['renders/x.png']
            if 'temporal_review' in g:
                g['temporal_review']['realtime_playback'] = True
        self.assertTrue(any('proxy assets remain' in e for e in errors_of(c)))
        c['assets'][2]['fidelity'] = 'final'
        self.assertEqual(errors_of(c), [])


class GateRules(unittest.TestCase):
    def test_ladder_order(self):
        c = copy.deepcopy(EXAMPLE)
        c['gates'][1]['status'] = 'PASS'
        c['gates'][1]['evidence'] = ['renders/integration.png']
        self.assertTrue(any('approvals follow the ladder' in e for e in errors_of(c)))

    def test_pass_needs_evidence(self):
        c = copy.deepcopy(EXAMPLE)
        c['gates'][0]['status'] = 'PASS'
        self.assertTrue(any('PASS without evidence' in e for e in errors_of(c)))

    def test_temporal_pass_needs_real_playback(self):
        c = copy.deepcopy(EXAMPLE)
        for g in c['gates'][:2]:
            g['status'], g['evidence'] = 'PASS', ['renders/still.png']
        c['gates'][2]['status'], c['gates'][2]['evidence'] = 'PASS', ['clips/fx.mp4']
        self.assertTrue(any('real-time playback' in e for e in errors_of(c)))

    def test_not_observed_needs_followup_owner(self):
        c = copy.deepcopy(EXAMPLE)
        c['gates'][2]['status'] = 'NOT_OBSERVED'
        self.assertTrue(any('followup_owner' in e for e in errors_of(c)))
        c['gates'][2]['followup_owner'] = 'client, on the full preview'
        self.assertEqual(errors_of(c), [])


class FxAndDelivery(unittest.TestCase):
    def test_fx_without_cause_or_dissipation(self):
        c = copy.deepcopy(EXAMPLE)
        del c['fx'][0]['story_cause']
        c['fx'][0]['dissipation'] = ''
        errs = errors_of(c)
        self.assertTrue(any('story_cause' in e for e in errs))
        self.assertTrue(any('dissipation' in e for e in errs))

    def test_simulation_needs_deterministic_cache(self):
        c = copy.deepcopy(EXAMPLE)
        c['fx'][0]['cache'] = {'path': 'cache/x'}
        self.assertTrue(any('deterministic' in e for e in errors_of(c)))

    def test_artistic_approximation_needs_reason(self):
        c = copy.deepcopy(EXAMPLE)
        c['fx'][0]['method'] = 'artistic_approximation'
        self.assertTrue(any('why_not_simulated' in e for e in errors_of(c)))

    def test_fx_proof_gates_must_exist(self):
        c = copy.deepcopy(EXAMPLE)
        c['fx'][0]['microclip_gate'] = 'G9'
        self.assertTrue(any('microclip_gate' in e for e in errors_of(c)))

    def test_frames_must_match_fps_times_duration(self):
        c = copy.deepcopy(EXAMPLE)
        c['deliverable']['frames'] = 60
        self.assertTrue(any('fps x duration' in e for e in errors_of(c)))

    def test_undeclared_upscale(self):
        c = copy.deepcopy(EXAMPLE)
        c['deliverable']['render_resolution'] = [960, 540]
        self.assertTrue(any('upscale' in e for e in errors_of(c)))
        c['deliverable']['upscale_declared'] = True
        self.assertEqual(errors_of(c), [])


class EvidenceAndOwners(unittest.TestCase):
    """Evidence items and review owners are content: blank strings fail, wrong types are input errors."""

    def passed_first_gate(self, evidence):
        c = copy.deepcopy(EXAMPLE)
        c['gates'][0]['status'] = 'PASS'
        c['gates'][0]['evidence'] = evidence
        return c

    def test_pass_gate_with_blank_evidence_fails(self):
        for evidence in ([''], ['   '], ['renders/ok.png', ' ']):
            with self.subTest(evidence=evidence):
                self.assertTrue(any('evidence' in e for e in errors_of(self.passed_first_gate(evidence))))
        self.assertEqual(errors_of(self.passed_first_gate(['renders/baseline.png'])), [])

    def test_non_string_evidence_is_an_input_error(self):
        for evidence in ([None], [1], [['x']], [True]):
            with self.subTest(evidence=evidence), self.assertRaises(ValueError):
                qc.lint(self.passed_first_gate(evidence))

    def test_cli_null_and_blank_evidence(self):
        script = str(PILOT / 'scripts' / 'quality_contract.py')
        with tempfile.TemporaryDirectory() as tmp:
            for evidence, code in (([None], 2), (['  '], 1), ([''], 1)):
                path = Path(tmp) / 'c.json'
                path.write_text(json.dumps(self.passed_first_gate(evidence)), encoding='utf-8')
                r = subprocess.run([sys.executable, script, str(path)], capture_output=True, text=True)
                with self.subTest(evidence=evidence):
                    self.assertEqual(r.returncode, code, r.stdout + r.stderr)

    def test_blank_or_non_string_owners(self):
        c = copy.deepcopy(EXAMPLE)
        c['gates'][2]['temporal_review']['reviewer'] = '  '
        self.assertTrue(any('temporal_review.reviewer' in e for e in errors_of(c)))
        c = copy.deepcopy(EXAMPLE)
        c['gates'][2]['status'] = 'NOT_OBSERVED'
        c['gates'][2]['followup_owner'] = ' '
        self.assertTrue(any('followup_owner' in e for e in errors_of(c)))
        for field, value in (('followup_owner', 5), ('reviewer', ['client']), ('reviewer', 7)):
            c = copy.deepcopy(EXAMPLE)
            g = c['gates'][2]
            if field == 'reviewer':
                g['temporal_review']['reviewer'] = value
            else:
                g[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                qc.lint(c)

    def test_not_observed_with_followup_owner_needs_no_reviewer(self):
        c = copy.deepcopy(EXAMPLE)
        g = c['gates'][2]
        g['status'] = 'NOT_OBSERVED'
        g['followup_owner'] = 'client, on the full preview'
        del g['temporal_review']
        self.assertEqual(errors_of(c), [])


class InputSchema(unittest.TestCase):
    def test_bool_and_non_finite_numbers_are_rejected(self):
        for field, value in (('fps', True), ('frames', True), ('duration_s', True), ('fps', float('nan')),
                             ('duration_s', float('inf')), ('resolution', [True, True]),
                             ('render_resolution', [True, 1])):
            with self.subTest(field=field, value=value):
                c = copy.deepcopy(EXAMPLE)
                c['deliverable'][field] = value
                self.assertEqual(qc.lint(c)['status'], 'FAIL')

    def test_all_bool_deliverable_numbers_fail(self):
        c = copy.deepcopy(EXAMPLE)
        c['deliverable'].update(fps=True, frames=True, duration_s=True)
        self.assertEqual(qc.lint(c)['status'], 'FAIL')

    STRUCTURE = (('deliverable', []), ('deliverable', 'x'), ('references', {'id': 'R1'}), ('criteria', 'C1'),
                 ('gates', [['G1']]), ('assets', [None]), ('fx', ['fire']))

    def test_wrong_container_types_are_input_errors(self):
        for key, value in self.STRUCTURE:
            with self.subTest(key=key, value=value):
                c = copy.deepcopy(EXAMPLE)
                c[key] = value
                with self.assertRaises(ValueError):
                    qc.lint(c)
        for mutate in (lambda c: c['gates'][2].__setitem__('temporal_review', 'client'),
                       lambda c: c['fx'][0].__setitem__('cache', 'cache/x'),
                       lambda c: c['criteria'][0].__setitem__('evidence', 'still_full'),
                       lambda c: c['gates'][0].__setitem__('criteria', 'C1')):
            c = copy.deepcopy(EXAMPLE)
            mutate(c)
            with self.subTest(contract=c), self.assertRaises(ValueError):
                qc.lint(c)
        with self.assertRaises(ValueError):
            qc.lint([])

    def test_cli_structure_errors_exit_2(self):
        script = str(PILOT / 'scripts' / 'quality_contract.py')
        with tempfile.TemporaryDirectory() as tmp:
            for key, value in self.STRUCTURE[:2]:
                c = copy.deepcopy(EXAMPLE)
                c[key] = value
                path = Path(tmp) / 'c.json'
                path.write_text(json.dumps(c), encoding='utf-8')
                r = subprocess.run([sys.executable, script, str(path)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertEqual(json.loads(r.stderr)['status'], 'ERROR')
                self.assertNotIn('Traceback', r.stderr)

    def test_duplicate_ids_are_rejected(self):
        for key in ('criteria', 'gates', 'references', 'assets'):
            with self.subTest(key=key):
                c = copy.deepcopy(EXAMPLE)
                dup = copy.deepcopy(c[key][0])
                c[key].append(dup)
                self.assertTrue(any('duplicate' in e for e in errors_of(c)), errors_of(c))

    def test_template_lists_every_asset_source_the_linter_accepts(self):
        template = (PILOT / 'templates' / 'quality-contract.md').read_text(encoding='utf-8')
        line = next(ln for ln in template.splitlines() if 'source (' in ln and 'fidelity (final' in ln)
        for source in qc.ASSET_SOURCES:
            self.assertIn(source, line)


if __name__ == '__main__':
    unittest.main()
