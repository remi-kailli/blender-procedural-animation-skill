"""Suite-level contract tests: structure, portability, language, doc/code consistency.

No network, stdlib only. These tests check that the documented process stays
internally consistent with the tools that enforce it; they do not judge films.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import PILOT, REPO, SKILLS, SUITE, load_script

VALIDATOR = PILOT / 'scripts' / 'validate_suite.py'
RECIPES = (PILOT / 'scripts' / 'blender_recipe_check.py').read_text(encoding='utf-8')
qc = load_script(PILOT / 'scripts' / 'quality_contract.py')


def md_files():
    return sorted(SKILLS.rglob('*.md'))


def read(p):
    return Path(p).read_text(encoding='utf-8-sig')


def frontmatter(text):
    parts = text.split('---', 2)
    return dict(re.findall(r'^(\w+):\s*(.*?)\s*$', parts[1], re.M))


class Structure(unittest.TestCase):
    def test_validator_passes_on_repository_skills(self):
        r = subprocess.run([sys.executable, str(VALIDATOR), '--skills-root', str(SKILLS)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr)
        names = load_script(VALIDATOR).NAMES
        self.assertEqual(json.loads(r.stdout)['skills_checked'], len(names))
        # The validator's list may lag a newly added skill, never name an unknown one.
        self.assertLessEqual(set(names), set(SUITE))

    def test_exactly_the_suite_skills_no_router(self):
        found = sorted(p.parent.name for p in SKILLS.glob('*/SKILL.md'))
        self.assertEqual(found, sorted(SUITE))
        self.assertEqual(len(list(SKILLS.rglob('SKILL.md'))), len(SUITE))

    def test_frontmatter_conventions(self):
        for name in SUITE:
            text = read(SKILLS / name / 'SKILL.md')
            self.assertTrue(text.startswith('---\n'), name)
            fm = frontmatter(text)
            self.assertEqual(fm['name'], name)
            desc = fm['description'].strip('"')
            self.assertLessEqual(len(desc), 60, name)
            self.assertTrue(desc.endswith('.'), name)
            self.assertRegex(fm['version'], r'^\d+\.\d+\.\d+$')
            self.assertLess(len(text), 20000, f'{name} SKILL.md is growing sediment; move detail to references')

    def test_validator_catches_orphans_and_broken_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'skills'
            shutil.copytree(SKILLS, root, ignore=shutil.ignore_patterns('__pycache__'))
            (root / 'three-d-lookdev' / 'references' / 'forgotten-notes.md').write_text('# notes\n', encoding='utf-8')
            skill = root / 'three-d-staging' / 'SKILL.md'
            skill.write_text(read(skill) + '\nSee `references/missing-file.md`.\n', encoding='utf-8')
            r = subprocess.run([sys.executable, str(VALIDATOR), '--skills-root', str(root)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            problems = [p for s in json.loads(r.stdout)['skills'] for p in s['problems']]
            self.assertTrue(any('orphan document references/forgotten-notes.md' in p for p in problems), problems)
            self.assertTrue(any('unresolved local link references/missing-file.md' in p for p in problems), problems)

    def test_orphan_with_a_name_used_by_another_skill_is_still_an_orphan(self):
        """A generic file name cited by one skill must not un-orphan the same name in another skill."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'skills'
            shutil.copytree(SKILLS, root, ignore=shutil.ignore_patterns('__pycache__'))
            for name in ('three-d-lookdev', 'three-d-staging'):
                (root / name / 'references' / 'shared-notes.md').write_text('# notes\n', encoding='utf-8')
            skill = root / 'three-d-lookdev' / 'SKILL.md'
            skill.write_text(read(skill) + '\nSee `references/shared-notes.md`.\n', encoding='utf-8')
            r = subprocess.run([sys.executable, str(VALIDATOR), '--skills-root', str(root)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout[-2000:])
            by_skill = {s['name']: s['problems'] for s in json.loads(r.stdout)['skills']}
            orphan = 'orphan document references/shared-notes.md'
            self.assertTrue(any(orphan in p for p in by_skill['three-d-staging']), by_skill['three-d-staging'])
            self.assertFalse(any(orphan in p for p in by_skill['three-d-lookdev']), by_skill['three-d-lookdev'])

    def test_generic_workbench_unreferenced_in_its_own_skill_is_an_orphan(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'skills'
            shutil.copytree(SKILLS, root, ignore=shutil.ignore_patterns('__pycache__'))
            folder = root / 'three-d-rigging'
            for md in folder.rglob('*.md'):
                if md.name != 'workbench.md':
                    md.write_text(read(md).replace('references/workbench.md', 'the workbench'), encoding='utf-8')
            r = subprocess.run([sys.executable, str(VALIDATOR), '--skills-root', str(root)],
                               capture_output=True, text=True)
            by_skill = {s['name']: s['problems'] for s in json.loads(r.stdout)['skills']}
            self.assertTrue(any('orphan document references/workbench.md' in p for p in by_skill['three-d-rigging']),
                            by_skill['three-d-rigging'])


class Portability(unittest.TestCase):
    PERSONAL = re.compile(r'[A-Za-z]:[/\\]Users[/\\]|/home/[a-z]|\bOctet\b|\bKailli\b|\bColibri\b|(?:Noir|Maison)[ _]Braise|kail\.li|octet_vi|'
                          r'\btreg\b|delegate_task|\bA2A\b', re.IGNORECASE)
    HOST_SYNTAX = re.compile(r'\bMEDIA:')

    def test_no_personal_paths_project_tokens_or_host_specific_tools(self):
        hits = []
        for p in list(SKILLS.rglob('*')) + list((REPO / 'tests').rglob('*.py')):
            if p.is_file() and p.suffix in ('.md', '.py', '.json', '.sh') and p.name not in (
                    'validate_suite.py', 'test_suite_docs.py'):
                for i, line in enumerate(read(p).splitlines(), 1):
                    if self.PERSONAL.search(line) or self.HOST_SYNTAX.search(line):
                        hits.append(f'{p.relative_to(REPO)}:{i}: {line.strip()[:100]}')
        self.assertEqual(hits, [])

    def test_skills_are_english(self):
        french = re.compile(r'\b(?:les|des|une|avec|sans|pour|dans|être|très|mais|où|sont|cette)\b|[éèêàçù]')
        hits = []
        for p in md_files():
            for i, line in enumerate(read(p).splitlines(), 1):
                if french.search(line):
                    hits.append(f'{p.relative_to(REPO)}:{i}: {line.strip()[:100]}')
        self.assertEqual(hits, [])

    MOTIF = re.compile(r'\b(?:art[ -]deco|neons?|palm trees?|palms? (?:lining|along)|sunsets?|'
                       r'wet (?:asphalt|street|road)s?|puddles?|cyberpunk)\b', re.IGNORECASE)
    QUALIFIER = re.compile(r'\b(?:never|not|no|unless|only|if|when|example|e\.g\.|avoid|without|nothing|'
                           r'neither|nor|imported|past|copied)\b', re.IGNORECASE)

    def motif_hits(self, lines):
        return [ln for ln in lines if self.MOTIF.search(ln) and not self.QUALIFIER.search(ln)]

    def test_motif_check_discriminates(self):
        self.assertEqual(len(self.motif_hits(['Light every street at sunset with neon signs.'])), 1)
        self.assertEqual(self.motif_hits(['Never impose neon signs or a sunset by default.',
                                          'Check the palm orientation of each hand.']), [])

    def test_aesthetic_motifs_are_never_prescribed(self):
        """A past project's motifs may appear only as conditions, negations or examples."""
        hits = []
        for p in md_files():
            for i, line in enumerate(read(p).splitlines(), 1):
                if self.motif_hits([line]):
                    hits.append(f'{p.relative_to(REPO)}:{i}: {line.strip()[:120]}')
        self.assertEqual(hits, [])


class ProcessConditions(unittest.TestCase):
    """Essential rules must stay present where agents look for them.

    These are keyword checks on the documents: they prove a rule is still written down,
    not that a tool or Blender behaves as described. Behaviour is asserted by the tool
    tests and by the recipe fixture (test_blender_fixtures.py).
    """

    def assertMentions(self, path, *patterns):
        text = read(path)
        for pat in patterns:
            self.assertRegex(text, pat, f'{path.relative_to(REPO)} lost: {pat}')

    def test_pilot_routes_to_the_quality_machinery(self):
        self.assertMentions(PILOT / 'SKILL.md', r'references/visual-quality-contract\.md',
                            r'references/fx-and-simulation\.md', r'references/mechanical-motion\.md',
                            r'scripts/quality_contract\.py', r'scripts/approval_manifest\.py',
                            r'(?i)inspect every reference.*before writing scene code', r'stop points',
                            r'(?i)baseline still.*integration still', r'(?i)never upscaled into fake HD',
                            r'(?i)micro clip of about 3 s')

    def test_every_craft_skill_points_to_the_relevant_guide(self):
        expectations = {
            'three-d-lookdev': [r'visual-quality-contract\.md', r'references/workbench\.md` §9-10'],
            'three-d-modeling': [r'references/environments-and-props\.md', r'(?i)poor proxy'],
            'three-d-quality-review': [r'templates/artistic-review\.md', r'(?i)visual reading.*scene property'],
            'three-d-finishing': [r'approval_manifest\.py', r'blender_scene_audit\.py', r'(?i)fake detail'],
            'three-d-body-animation': [r'mechanical-motion\.md', r'(?i)noise is not acting'],
            'three-d-hands-contacts': [r"(?i)prop's frame", r'(?i)reach envelope'],
            'three-d-rigging': [r'(?i)reproduces the approved pose', r'(?i)preserved world matrices'],
            'three-d-mise-en-scene': [r'(?i)mandatory on any animated shot', r'(?i)\*\*one\*\* staging',
                                      r'(?i)re-applicable staging script', r'(?i)shared timeline',
                                      r'references/blind-evaluation\.md` \(optional\)', r'three-d-staging'],
            'three-d-staging': [r'artistic-review\.md', r'(?i)tempo map', r'(?i)no animatic or video before approval',
                                r'three-d-mise-en-scene'],
        }
        for name, pats in expectations.items():
            self.assertMentions(SKILLS / name / 'SKILL.md', *pats)

    def test_documented_vocabulary_matches_the_linter(self):
        contract_doc = read(PILOT / 'templates' / 'quality-contract.md')
        guide = read(PILOT / 'references' / 'visual-quality-contract.md')
        for word in qc.AXES + qc.EVIDENCE + qc.STAGES:
            self.assertIn(word, contract_doc, f'template does not document {word!r}')
        for tier in qc.FIDELITY:
            self.assertIn(f'**{tier}**', guide)
        for stage in qc.STAGES:
            self.assertIn(f'| {stage} |', guide)
        fx_doc = read(PILOT / 'references' / 'fx-and-simulation.md')
        for cls in ('Fire', 'Explosion', 'Smoke', 'Rain', 'Spray', 'Sparks', 'Debris', 'Speed'):
            self.assertIn(f'| {cls}', fx_doc)
        fx_template = read(PILOT / 'templates' / 'fx-contract.md')
        for key in ('story_cause',):
            self.assertIn(key, fx_template)

    def test_cited_blender_api_is_named_in_the_recipe_fixture(self):
        """Keyword check only: every cited API name appears in blender_recipe_check.py."""
        api = re.compile(r'`[^`]*?\b((?:bpy|bpy_extras)\.[A-Za-z_][\w.]*)')
        props = re.compile(r'`((?:render|cycles)\.[a-z_]+)`')
        missing = []
        for p in md_files():
            text = read(p)
            for ident in api.findall(text) + props.findall(text):
                short = ident.split('.', 1)[1] if ident.startswith('bpy_extras.') else ident
                if ident not in RECIPES and short not in RECIPES:
                    missing.append(f'{p.relative_to(REPO)}: {ident}')
        self.assertEqual(missing, [], 'cite only Blender API named in blender_recipe_check.py (keyword check)')
        guide = read(PILOT / 'references' / 'visual-quality-contract.md')
        recipe = 'child.matrix_parent_inverse = p.matrix_world.inverted()'
        self.assertIn(recipe.split('; ')[-1], RECIPES)
        self.assertIn('matrix_parent_inverse = p.matrix_world.inverted()', guide)

    def test_script_defaults_documented_where_the_tool_is_described(self):
        vma = load_script(PILOT / 'scripts' / 'vehicle_motion_audit.py')
        doc = read(PILOT / 'references' / 'mechanical-motion.md')
        for key, value in vma.DEFAULTS.items():
            if key in ('min_speed_mps', 'strobe_band'):
                continue
            self.assertRegex(doc, rf'"{key}": {value}\b', f'{key} default not documented as a default')
        self.assertIn('not production values', doc)

    def test_recipe_claims_in_docs_are_asserted_by_named_recipes(self):
        """Docs that say 'verified by blender_recipe_check.py' must point at a recipe that asserts it."""
        fx_doc = read(PILOT / 'references' / 'fx-and-simulation.md')
        self.assertIn('`cloth_cache_after_reopen`', fx_doc)
        self.assertIn('`wind_effector`', fx_doc)
        techniques = read(PILOT / 'references' / 'techniques.md')
        self.assertIn('`action_fcurves_access`', techniques)
        for name in ('cloth_cache_after_reopen', 'wind_effector', 'action_fcurves_access'):
            self.assertRegex(RECIPES, rf"record\('{name}'")

    def test_readme_does_not_promise_failing_on_reported_only_frames(self):
        readme = read(REPO / 'README.md')
        row = next(ln for ln in readme.splitlines() if ln.startswith('| `approval_manifest.py`'))
        self.assertNotIn('no stale or stuck frames', row)
        self.assertIn('reports', row)

    def test_audit_commands_disable_autoexec_and_propagate_python_errors(self):
        for p in md_files():
            for i, line in enumerate(read(p).splitlines(), 1):
                if 'blender_scene_audit.py' in line and '--python' in line:
                    with self.subTest(f'{p.name}:{i}'):
                        self.assertIn('--disable-autoexec', line)
                        self.assertIn('--python-exit-code', line)
        audit_src = read(PILOT / 'scripts' / 'blender_scene_audit.py')
        self.assertIn('--disable-autoexec', audit_src)
        self.assertIn('--python-exit-code', audit_src)
        for flag in ('--disable-autoexec', '--python-exit-code'):
            self.assertGreaterEqual(RECIPES.count(flag), 2, flag)


if __name__ == '__main__':
    unittest.main()
