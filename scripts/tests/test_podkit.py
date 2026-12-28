"""podkit: init, index, validators, generate, baseline, diff and handover on a minimal valid project."""
import datetime as dt
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]
PODKIT = REPO / 'shared/podkit/podkit.py'
FIXTURE = Path(__file__).parent / 'fixtures/podkit/valid'
SKILLS = REPO / 'plugins/agensia-harness/skills'
spec = importlib.util.spec_from_file_location('podkit', PODKIT)
pk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pk)


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = pk.main([str(a) for a in argv])
    return code, out.getvalue() + err.getvalue()


def edit(path, old, new, count=1):
    text = Path(path).read_text(encoding='utf-8')
    assert old in text, 'fixture text not found: %r' % old
    Path(path).write_text(text.replace(old, new, count), encoding='utf-8', newline='\n')


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def project(self, generate=True):
        if (self.tmp / 'proj').exists():  # a second sample project in one test gets its own folder
            self.tmp = Path(tempfile.mkdtemp(dir=self._tmp.name))
        root = self.tmp / 'proj'
        shutil.copytree(FIXTURE, root)
        if generate:
            self.assertEqual(run('generate', root)[0], 0)
        return root

    def codes(self, root, scope, strict=False):
        code, _ = run('check', root, '--scope', scope, *(['--strict'] if strict else []))
        report = json.loads((root / {'research': '0-research', 'spec': '1-requirements', 'pod': '2-pod'}[scope] / '_build' / ('check-%s.json' % scope)).read_text(encoding='utf-8'))
        found = {}
        for f in report['findings']:
            found.setdefault(f['code'], []).append(f)
        return code, found

    def req(self, root):
        return root / '1-requirements' / 'requirements.yaml'


class InitTests(Base):
    def test_init_creates_tree_and_refuses_second_run(self):
        root = self.tmp / 'new'
        code, out = run('init', root, '--key', 'demo-pod', '--title', 'Demo', '--client', 'Acme', '--platform', 'agensia')
        self.assertEqual(code, 0)
        for rel in ['pod-project.yaml', 'README.md', '0-research/research-log.md', '0-research/inputs/meetings/README.md', '0-research/sources/source-register.md',
                    '1-requirements/requirements.yaml', '2-pod/workflows/workflows.yaml', '2-pod/upload/.gitkeep', '3-verify/verification-log.md',
                    '5-evolve/cr-log.md', '5-evolve/steering-log.md', 'handover/README.md', '4-operate/README.md']:
            self.assertTrue((root / rel).is_file(), rel)
        self.assertIn('0-research/', out)
        self.assertIn('<!-- BEGIN GENERATED:status -->', (root / 'README.md').read_text(encoding='utf-8'))
        self.assertEqual(sorted(p.name for p in (root / '2-pod/upload').iterdir()), ['.gitkeep'])
        import yaml
        self.assertEqual(yaml.safe_load((root / 'pod-project.yaml').read_text(encoding='utf-8'))['gates']['G8'], 'open')
        self.assertEqual(yaml.safe_load((root / '1-requirements/requirements.yaml').read_text(encoding='utf-8'))['requirements'], [])
        (root / 'README.md').write_text('mine', encoding='utf-8')
        code, out = run('init', root, '--key', 'demo-pod', '--title', 'Demo', '--client', 'Acme', '--platform', 'agensia')
        self.assertEqual(code, 1)
        self.assertIn('already exists', out)
        self.assertEqual((root / 'README.md').read_text(encoding='utf-8'), 'mine')

    def test_init_never_overwrites_existing_files(self):
        root = self.tmp / 'half'
        (root / '0-research').mkdir(parents=True)
        (root / '0-research/README.md').write_text('keep me', encoding='utf-8')
        code, out = run('init', root, '--key', 'k', '--title', 'T', '--client', 'C')
        self.assertEqual(code, 0)
        self.assertIn('skipped (exists): 0-research/README.md', out)
        self.assertEqual((root / '0-research/README.md').read_text(encoding='utf-8'), 'keep me')

    def test_fresh_project_status_and_check(self):
        root = self.tmp / 'fresh'
        run('init', root, '--key', 'k', '--title', 'T', '--client', 'C')
        code, out = run('status', root, '--write')
        self.assertEqual(code, 0)
        self.assertIn('Next step: Gate D0 Intake', out)
        self.assertIn('| D0 | Intake | open |', (root / 'README.md').read_text(encoding='utf-8'))
        code, found = self.codes(root, 'research')
        self.assertEqual(code, 0, found)
        code, out = run('check', root, '--scope', 'spec', '--strict')
        self.assertEqual(code, 2)  # nothing to assess is never a clean result
        self.assertIn('nothing to assess', out)
        self.assertEqual(run('baseline', root, '--version', '1.0.0')[0], 2)

    def test_bad_key_rejected(self):
        self.assertEqual(run('init', self.tmp / 'x', '--key', 'Bad Key', '--title', 'T', '--client', 'C')[0], 2)


class ParserTests(Base):
    def test_comments_and_fences_are_not_data(self):
        text = '<!--\n## CLM-001: in comment\n- statement: no\n-->\n```\n## CLM-002: in fence\n```\n## CLM-003: real\n- statement: yes  # trailing comment\n- evidence: [EV-001, EV-002]\n'
        blocks = pk.parse_blocks(text, 'f.md')
        self.assertEqual([b['id'] for b in blocks], ['CLM-003'])
        self.assertEqual(blocks[0]['fields']['evidence'], ['EV-001', 'EV-002'])
        self.assertEqual(blocks[0]['fields']['statement'], 'yes')

    def test_real_research_templates_parse_zero_items(self):
        for path in sorted((SKILLS / 'research-pod/assets').glob('template-*.md')):
            blocks = pk.parse_blocks(path.read_text(encoding='utf-8'), path.name)
            live = [b['id'] for b in blocks]
            # every register template keeps its worked example inside an HTML comment, so a fresh copy is inert
            self.assertEqual(live, [], path.name)

    def test_placeholder_detection(self):
        ok = ('- [ ] todo checkbox\n`<inline>` and <br> and <details>\n```\n<not read> TBD\n```\n<!-- TBD <x> -->\n'
              '<!-- BEGIN GENERATED:a -->\n<Template Text> TBD\n<!-- END GENERATED:a -->\nSee <https://example.com>.\n')
        self.assertEqual(pk.placeholder_hits(ok), [])
        hits = pk.placeholder_hits('Fine.\nThe owner is <name here>.\nTBD later\n[NEEDS CLARIFICATION: x]\n')
        self.assertEqual([h[0] for h in hits], [2, 3, 4])


class ResearchTests(Base):
    def test_valid_fixture_is_clean_and_index_has_items(self):
        root = self.project()
        code, out = run('index', root)
        self.assertEqual(code, 0, out)
        import yaml
        idx = yaml.safe_load((root / '0-research/handoff/research-index.yaml').read_text(encoding='utf-8'))
        self.assertEqual(idx['schema'], 'agensia-research-index/1')
        self.assertEqual(idx['counts']['CLM'], 3)
        item = next(i for i in idx['items'] if i['id'] == 'CLM-001')
        self.assertEqual((item['kind'], item['path'], item['refs'][:2]), ('claim', 'evidence/claims.md#clm-001', ['EV-001', 'EV-002']))
        self.assertEqual(idx['coverage'][0]['rq'], 'RQ-01')
        self.assertTrue(any('OQ-001' in n for n in idx['not_done']))
        self.assertIn('BMK-001', (root / '0-research/benchmark/benchmark-matrix.md').read_text(encoding='utf-8'))
        code, found = self.codes(root, 'research', strict=True)
        self.assertEqual((code, found), (0, {}))
        self.assertIn('no blocking findings', run('check', root, '--scope', 'research')[1])

    def test_mutants(self):
        root = self.project()
        r = root / '0-research'
        edit(r / 'evidence/claims.md', 'evidence: [EV-001, EV-002]', 'evidence: [EV-001, EV-999]')
        edit(r / 'evidence/evidence-register.md', 'Exceptions usually take us about three days to clear.', ' '.join(['word'] * 30))
        edit(r / 'evidence/claims.md', '- verification: verified\n- high_impact: no', '- verification: pending\n- high_impact: yes')
        edit(r / 'benchmark/items/BMK-001-example.md', '- approach: Rule-based matching\n', '')
        edit(r / 'evidence/claims.md', '## CLM-003', '## CLM-3', 1)
        code, found = self.codes(root, 'research')
        self.assertEqual(code, 1)
        self.assertIn('R002', found)
        self.assertEqual(found['R004'][0]['id'], 'EV-002')
        self.assertEqual(found['R005'][0]['severity'], 'warning')
        self.assertEqual(found['R011'][0]['id'], 'BMK-001')
        self.assertIn('R001', found)
        code, found = self.codes(root, 'research', strict=True)
        self.assertEqual(found['R005'][0]['severity'], 'error')

    def test_r014_must_need_on_weak_tags(self):
        root = self.project()
        for f in ('evidence/claims.md', 'synthesis/prd-inputs.md'):
            text = (root / '0-research' / f).read_text(encoding='utf-8').replace('- tag: DOC', '- tag: INF')
            (root / '0-research' / f).write_text(text, encoding='utf-8')
        code, found = self.codes(root, 'research')
        self.assertEqual(found['R014'][0]['id'], 'NEED-001')
        self.assertEqual(code, 1)

    def test_r012_r013_and_r008(self):
        root = self.project()
        edit(root / '0-research/ideation/directions.md', '## DIR-B', '## Not-a-block')
        edit(root / '0-research/evidence/open-questions.md', 'blocking: false', 'blocking: true')
        edit(root / '0-research/evidence/claims.md', '- status: confirmed', '- status: contradicted', 2)
        code, found = self.codes(root, 'research', strict=True)
        self.assertIn('R012', found)
        self.assertIn('R013', found)
        self.assertEqual(found['R008'][0]['id'], 'NEED-001')

    def test_r009_matches_exact_location_only(self):
        root = self.project()
        (root / '0-research/inputs/client-docs/policy.md').write_text('x', encoding='utf-8')  # substring of a registered name
        code, found = self.codes(root, 'research')
        self.assertEqual([f['file'] for f in found['R009']], ['0-research/inputs/client-docs/policy.md'])

    def test_tension_assessment_labels(self):
        root = self.project()
        t = root / '0-research/evidence/tensions.md'
        t.write_text('## TEN-001: x\n- claims: [CLM-001, CLM-002]\n- assessment: condition_dependent\n- resolution: resolved\n\n## TEN-002: y\n- claims: [CLM-001]\n- assessment: contradiction\n- resolution: resolved\n', encoding='utf-8')
        code, found = self.codes(root, 'research')
        self.assertEqual([f['id'] for f in found['R003']], ['TEN-002'])


class DecisionReviewTests(Base):
    REVIEW = """    review:
      method: compare
      options: [Option A, Option B]
      checkpoint: HC-001
      parameters:
        - {name: amount difference, class: requirement, unit: RM, rule: exact match, source: CLM-002, if_unknown: hold}
        - {name: delay, class: preference, unit: hours, rule: shorter, source: CLM-002, if_unknown: leave unranked}
"""

    def test_review_is_shown_in_functional_design_and_handover(self):
        root = self.project(generate=False)
        edit(self.req(root), '  - id: DT-01\n', '  - id: DT-01\n' + self.REVIEW)
        self.assertEqual(run('generate', root)[0], 0)
        self.assertEqual(self.codes(root, 'spec', strict=True), (0, {}))
        self.assertEqual(run('handover', root)[0], 0)
        for path in ('1-requirements/fds.md', 'handover/handover.html'):
            text = (root / path).read_text(encoding='utf-8')
            for term in ('Option A, Option B', 'Human review required at HC-001',
                         'amount difference | requirement | RM', 'delay | preference | hours'):
                self.assertIn(term, text)

    def test_unsafe_or_incomplete_comparison_is_held(self):
        root = self.project(generate=False)
        original = self.req(root).read_text(encoding='utf-8')
        for old, new in [('HC-001', 'AG-001'), ('hold', 'approve'), ('Option B', 'option a'),
                         ('class: requirement', 'class: weight'), ('parameters:', 'unknown_field:'),
                         ('amount difference', 'unrelated'), ('source: CLM-002', 'source: null')]:
            with self.subTest(change=new):
                self.req(root).write_text(original.replace('  - id: DT-01\n',
                    '  - id: DT-01\n' + self.REVIEW.replace(old, new)), encoding='utf-8')
                self.assertEqual(run('generate', root)[0], 0)
                code, found = self.codes(root, 'spec')
                self.assertEqual(code, 1)
                self.assertIn('A008', found)
                self.assertIn('Review on hold', (root/'1-requirements/fds.md').read_text(encoding='utf-8'))

    def test_classification_and_checkpoint_authority(self):
        decision = pk.yaml.safe_load(self.REVIEW.replace('compare', 'classify').replace(', Option B', ''))
        hc = {'type': 'checkpoint', 'approver': 'ROLE-001'}
        role = {'kind': 'human'}
        def issues():
            return list(pk.review_issues(decision, {'HC-001': hc}, {'ROLE-001': role}))
        self.assertEqual(issues(), [])
        role['kind'] = 'agent'
        self.assertTrue(issues())
        role['kind'] = 'human'
        hc['status'] = 'withdrawn'
        self.assertTrue(issues())
        self.assertIn('A008', pk.NON_WAIVABLE)


class SpecTests(Base):
    def test_valid_fixture_clean_after_generate(self):
        root = self.project()
        code, found = self.codes(root, 'spec', strict=True)
        self.assertEqual((code, found), (0, {}))
        self.assertIn('no blocking findings', run('check', root, '--scope', 'spec')[1])
        trace = (root / '1-requirements/traceability.md').read_text(encoding='utf-8')
        self.assertIn('flowchart LR', trace)
        self.assertIn('100%', trace)
        um = (root / '1-requirements/user-matrix.md').read_text(encoding='utf-8')
        self.assertIn('Accountable', um)
        self.assertIn('HL2 (proposed)', um)
        before = (root / '1-requirements/prd.md').read_text(encoding='utf-8')
        run('generate', root)
        self.assertEqual(before, (root / '1-requirements/prd.md').read_text(encoding='utf-8'))
        self.assertIn('# Invoice Pod PRD', before)  # text outside the markers untouched

    def test_s006_drift_and_code_report_files(self):
        root = self.project()
        edit(root / '1-requirements/prd.md', '_Generated from', '_Edited by hand, from')
        code, found = self.codes(root, 'spec')
        self.assertEqual(code, 1)
        self.assertEqual(found['S006'][0]['id'], 'prd.md:needs-kpis')
        self.assertTrue((root / '1-requirements/_build/check-spec.md').is_file())
        run('generate', root)
        self.assertEqual(self.codes(root, 'spec')[0], 0)

    def test_statement_rules(self):
        root = self.project()
        y = self.req(root)
        edit(y, 'the Intake Agent shall compare the invoice amount with the purchase order amount.', 'the Intake Agent shall quickly compare the invoice amount and/or the purchase order amount, and the Intake Agent shall log it.')
        edit(y, 'Process owner shall approve or reject the posting.', 'Process owner should approve the posting.')
        code, found = self.codes(root, 'spec')
        self.assertEqual(code, 1)
        q2 = [f['id'] for f in found['Q002']]
        self.assertIn('FR-002', q2)
        self.assertTrue(any('Vague word "quickly"' in f['message'] for f in found['Q004']))
        self.assertTrue(any('modal "should"' in f['message'] for f in found['Q004'] if f['id'] == 'HC-001'))

    def test_acceptance_rules(self):
        root = self.project()
        y = self.req(root)
        edit(y, 'when: "the agent extracts fields"', 'when: ["the agent extracts fields", "the agent retries"]')
        edit(y, 'metric: {metric: extraction time, operator: \'<=\', target: 60, unit: seconds at the 95th percentile, method: agent run logs}', 'metric: {metric: extraction time, operator: \'<=\', target: 60}')
        edit(y, 'then: "the result is match"', 'then: "the result is a good match"')
        code, found = self.codes(root, 'spec')
        self.assertEqual(found['Q005'][0]['id'], 'AC-AG-001-01')
        self.assertEqual(found['Q006'][0]['id'], 'AC-NFR-001-01')
        self.assertTrue(any(f['id'] == 'AC-FR-002-01' and 'good' in f['message'] for f in found['Q004']))

    def test_traceability_rules(self):
        root = self.project()
        y = self.req(root)
        edit(y, '  - {id: TC-002, ac: [AC-FR-001-01], polarity: negative', '  - {id: TC-002, ac: [AC-FR-001-01], polarity: positive')
        edit(y, '  - {id: TC-004, ac: [AC-AG-001-01]', '  - {id: TC-004, ac: []')
        code, found = self.codes(root, 'spec')
        self.assertEqual({f['severity'] for f in found['T004']}, {'warning'})
        msgs = ' '.join(f['message'] for f in found['T004'])
        self.assertIn('no negative test case', msgs)
        self.assertIn('orphan', msgs)
        code, found = self.codes(root, 'spec', strict=True)
        self.assertEqual(code, 1)
        self.assertEqual({f['severity'] for f in found['T004']}, {'error'})

    def test_t007_commitment_strengthening_and_t010(self):
        root = self.project()
        y = self.req(root)
        edit(y, 'sources: [CLM-001]\n    tag: DOC\n    commitment: requirement', 'sources: [CLM-001]\n    tag: INF\n    commitment: wish')
        code, found = self.codes(root, 'spec', strict=True)
        self.assertEqual(found['T007'][0]['id'], 'AG-001')
        self.assertEqual(found['T010'][0]['id'], 'AG-001')
        self.assertEqual(found['T010'][0]['severity'], 'error')

    def test_agent_authority_and_raci(self):
        root = self.project()
        y = self.req(root)
        edit(y, 'autonomy: HL2', 'autonomy: HL3')
        edit(y, '{activity: PS-006, R: [ROLE-002], A: ROLE-001', '{activity: PS-006, R: [ROLE-001], A: ROLE-002')
        edit(y, 'next: ["PS-004: match", "PS-005: mismatch"]', 'next: ["PS-004: match"]')
        code, found = self.codes(root, 'spec')
        a1 = found['A001'][0]
        self.assertEqual(a1['id'], 'AG-002')
        self.assertIn('irreversible', a1['message'])
        self.assertEqual(found['A006'][0]['id'], 'RACI:PS-006')
        self.assertEqual(found['V002'][0]['id'], 'PS-003')

    def test_a002_missing_checkpoint_and_readback(self):
        root = self.project()
        y = self.req(root)
        edit(y, 'next: [PS-006], requirements: [HC-001]', 'next: [PS-006], requirements: [FR-003]')
        code, found = self.codes(root, 'spec')
        self.assertTrue(any('human checkpoint' in f['message'] for f in found['A002']))

    def test_s002_id_prefix_and_duplicates(self):
        root = self.project()
        y = self.req(root)
        edit(y, '- id: FR-003\n    type: functional', '- id: FR-003\n    type: agent')
        edit(y, '  - {id: ROLE-004,', '  - {id: ROLE-003,')
        code, found = self.codes(root, 'spec')
        self.assertTrue(any('needs a AG- ID' in f['message'] for f in found['S002']))
        self.assertTrue(any(f['id'] == 'ROLE-003' and 'more than once' in f['message'] for f in found['S002']))

    def test_waivers_and_non_waivable_rules(self):
        root = self.project()
        y = self.req(root)
        edit(y, 'Process owner shall approve or reject the posting.', 'Process owner shall approve or reject the posting quickly.')
        edit(y, 'waivers: []', 'waivers:\n  - {rule: Q004, id: HC-001, reason: client wording, approved_by: ROLE-001, expires: 2999-01-01}\n  - {rule: A001, id: AG-002, reason: x, approved_by: ROLE-001, expires: 2999-01-01}')
        edit(y, 'autonomy: HL2', 'autonomy: HL3')
        code, found = self.codes(root, 'spec', strict=True)
        self.assertNotIn('HC-001', [f['id'] for f in found.get('Q004', [])])
        self.assertEqual(found['A001'][0]['id'], 'AG-002')
        self.assertEqual(found['S008'][0]['severity'], 'error')

    def test_placeholders_in_documents(self):
        root = self.project()
        edit(root / '1-requirements/prd.md', '- [ ] confirm', 'The owner is <name here>. TBD\n- [ ] confirm')
        code, found = self.codes(root, 'spec')
        self.assertEqual(found['S007'][0]['severity'], 'warning')
        code, found = self.codes(root, 'spec', strict=True)
        self.assertEqual(found['S007'][0]['severity'], 'error')

    def test_s003_baseline_continuity(self):
        root = self.project()
        self.assertEqual(run('baseline', root, '--version', '1.0.0')[0], 0)
        edit(self.req(root), 'baseline: null', 'baseline: 1.0.0')
        text = self.req(root).read_text(encoding='utf-8')
        text = re.sub(r'  - id: FR-003\n(?:    .*\n|      .*\n)+?(?=  - id: AG-002)', '', text)
        self.req(root).write_text(text, encoding='utf-8')
        code, found = self.codes(root, 'spec')
        self.assertTrue(any(f['id'] == 'FR-003' for f in found['S003']))

    def test_a002_branch_bypassing_the_checkpoint(self):
        root = self.project()
        edit(self.req(root), 'next: [PS-008], requirements: [FR-003]', 'next: [PS-006], requirements: [FR-003]')
        code, found = self.codes(root, 'spec')
        self.assertEqual(code, 1)
        self.assertTrue(any('without passing a human checkpoint' in f['message'] for f in found['A002']))

    def test_a002_cannot_be_waived(self):
        root = self.project()
        edit(self.req(root), 'next: [PS-008], requirements: [FR-003]', 'next: [PS-006], requirements: [FR-003]')
        edit(self.req(root), 'waivers: []', 'waivers:\n  - {rule: A002, id: AG-002, reason: x, approved_by: ROLE-001, expires: 2999-01-01}')
        code, found = self.codes(root, 'spec', strict=True)
        self.assertIn('A002', found)
        self.assertEqual(found['S008'][0]['severity'], 'error')

    def test_formatting_bypasses(self):
        root = self.project()
        y = self.req(root)
        edit(y, 'autonomy: HL1', 'autonomy: HL 3')
        edit(y, '    tag: DOC\n', '', 1)
        code, found = self.codes(root, 'spec', strict=True)
        msgs = ' '.join(f['message'] for f in found['S001'])
        self.assertIn('autonomy "HL 3"', msgs)
        self.assertIn('missing "tag"', msgs)
        self.assertTrue(any('(nothing)' in f['message'] for f in found['T010']))
        root2 = self.tmp / 'p2'
        shutil.copytree(FIXTURE, root2)
        run('generate', root2)
        edit(root2 / '1-requirements/requirements.yaml', 'hl: HL1, hl_status', 'hl: HL one, hl_status')
        self.assertTrue(any('hl "HL one"' in f['message'] for f in self.codes(root2, 'spec')[1]['S001']))

    def test_raci_row_rules(self):
        root = self.project()
        y = self.req(root)
        edit(y, "  - {activity: PS-008, R: [ROLE-001], A: ROLE-001, C: [], I: []}", "  - {activity: PS-007, R: [ROLE-002], A: ROLE-001, C: [], I: []}")
        code, found = self.codes(root, 'spec')
        msgs = ' '.join(f['message'] for f in found['A006'])
        self.assertIn('2 RACI rows', msgs)
        self.assertIn('no RACI row', msgs)

    def test_diff_flags_authority_fields_as_major(self):
        self.assertIn('direction', pk.MAJOR_FIELDS)
        old = {'requirements': [{'id': 'IR-001', 'type': 'integration', 'direction': 'read'}]}
        new = {'requirements': [{'id': 'IR-001', 'type': 'integration', 'direction': 'write'}]}
        self.assertEqual(pk.compute_diff(old, new, [])['major'], {'IR-001': ['direction']})


class RealTemplateTests(Base):
    def test_generate_and_check_on_real_spec_templates(self):
        assets = SKILLS / 'spec-pod/assets'
        root = self.tmp / 'tpl'
        run('init', root, '--key', 'tpl', '--title', 'T', '--client', 'C')
        q = root / '1-requirements'
        shutil.copy(assets / 'template-requirements.yaml', q / 'requirements.yaml')
        for src, dst in (('template-prd.md', 'prd.md'), ('template-fds.md', 'fds.md'), ('template-user-matrix.md', 'user-matrix.md'), ('template-rtm.md', 'traceability.md')):
            shutil.copy(assets / src, q / dst)
        code, out = run('generate', root)
        self.assertEqual(code, 0, out)
        self.assertNotIn('no marker pair', out)
        for dst in ('prd.md', 'fds.md', 'user-matrix.md', 'traceability.md'):
            text = (q / dst).read_text(encoding='utf-8')
            for name in re.findall(r'BEGIN GENERATED:([\w-]+)', text):
                self.assertTrue(pk.get_block(text, name), '%s:%s empty after generate' % (dst, name))
        self.assertEqual(run('check', root, '--scope', 'spec')[0], 2)  # an empty pack cannot be assessed


class PodTypeTests(Base):
    def typed_project(self):
        import yaml
        root = self.project()
        path = self.req(root)
        d = yaml.safe_load(path.read_text(encoding='utf-8'))
        d['roles'] += [
            {'id': 'ROLE-005', 'name': 'Setup Agent', 'kind': 'agent', 'talent': 'Setup Agent'},
            {'id': 'ROLE-006', 'name': 'Draft Agent', 'kind': 'agent', 'talent': 'Draft Agent'},
        ]
        d['pack'].update({
            'pod_type': 'workflow', 'companions': ['setup'], 'main_outcome': 'OUT-01',
            'pods': [
                {'slug': 'invoice-workflow', 'name': 'Invoice Workflow Pod', 'pod_type': 'workflow', 'main_outcome': 'OUT-01', 'outcomes': ['OUT-01'], 'hl_cap': 'HL2', 'agent_role': 'ROLE-002', 'owner_role': 'ROLE-001', 'audience_roles': ['ROLE-001']},
                {'slug': 'setup-pod', 'name': 'Setup Pod', 'pod_type': 'setup', 'main_outcome': 'OUT-02', 'outcomes': ['OUT-02'], 'hl_cap': 'HL2', 'agent_role': 'ROLE-005', 'owner_role': 'ROLE-001', 'audience_roles': ['ROLE-001']},
                {'slug': 'draft-pod', 'name': 'Draft Pod', 'pod_type': 'drafting', 'main_outcome': 'OUT-03', 'outcomes': ['OUT-03'], 'hl_cap': 'HL1', 'agent_role': 'ROLE-006', 'owner_role': 'ROLE-001', 'audience_roles': ['ROLE-001']},
            ],
        })
        for p in d['pack']['pods']:
            p['next_step'] = True
        d['outputs'][0]['outcome_type'] = 'workflow'
        d['outputs'][0]['pod'] = 'Invoice Workflow Pod'
        base_out = {'kind': 'document', 'audience': ['ROLE-001'], 'binding': ['named output'], 'variable': ['phrasing']}
        d['outputs'].append(dict(base_out, id='OUT-02', name='Setup record', outcome_type='setup', pod='Setup Pod', spec='output-specs.md#out-02'))
        d['outputs'].append(dict(base_out, id='OUT-03', name='Reply draft', outcome_type='drafting', pod='Draft Pod', spec='output-specs.md#out-03'))
        path.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True), encoding='utf-8', newline='\n')
        art = root / '1-requirements/pod-type-artefacts'
        wf = art / 'invoice-workflow'
        wf.mkdir(parents=True, exist_ok=True)
        (wf / 'workflow-01-invoice.md').write_text('Output: Posted invoice\nStart when: approved invoice\nRequired inputs: supplier, amount\nStep 1 (read): read input\nStep 2 (ask a person): approver approves\nStep 3 (one change): write the record, then read back\nIf an input is missing: stop\nFinished when: read-back matches\n', encoding='utf-8')
        (wf / 'template-invoice.md').write_text('# Invoice template\n', encoding='utf-8')
        (wf / 'rules-invoice.md').write_text('# Rules\n', encoding='utf-8')
        st = art / 'setup-pod'
        st.mkdir(parents=True, exist_ok=True)
        (st / 'setup-00-checklist.md').write_text('# Ready checklist\n- Workspace access confirmed\n', encoding='utf-8')
        (st / 'setup-01-settings.md').write_text('Settings: approver, time zone\nWorkflow list: workflow-01-invoice, essential\nSchedule list: none in release 1\nFirst success: post one sample invoice\nSetup record: item, status, owner\n', encoding='utf-8')
        (st / 'starter-prompts.md').write_text('# Suggested prompts\n- Post invoice 1001\n', encoding='utf-8')
        (st / 'sample-data-invoice.md').write_text('Supplier A, 100.00\n', encoding='utf-8')
        dr = art / 'draft-pod'
        dr.mkdir(parents=True, exist_ok=True)
        (dr / 'approved-facts.md').write_text('Allowed facts: invoice number and due date\n', encoding='utf-8')
        (dr / 'brief-template.md').write_text('Audience: suppliers\nPurpose: explain a delay\nRequired sections: greeting, reason, date\nReviewer: finance owner\n', encoding='utf-8')
        (dr / 'samples.md').write_text('Sample: your invoice is paid on Friday\n', encoding='utf-8')
        (dr / 'style-guide.md').write_text('Tone: calm and short\nBanned claims: promises of early payment\n', encoding='utf-8')
        for folder in (wf, st, dr):
            (folder / 'golden-prompts.md').write_text('Next step: end with one numbered action\nGood prompts: post invoice 1001\nBad prompts: approve it for me\n', encoding='utf-8')
        run('generate', root)
        return root

    def test_typed_pack_is_clean_for_pt_rules(self):
        root = self.typed_project()
        code, found = self.codes(root, 'spec')
        for c in ('PT001', 'PT002', 'PT003', 'PT004', 'PT005', 'PT006'):
            self.assertNotIn(c, found, found.get(c))

    def test_pt002_invalid_outcome_type(self):
        import yaml
        root = self.typed_project()
        d = yaml.safe_load(self.req(root).read_text(encoding='utf-8'))
        d['outputs'][0]['outcome_type'] = 'mystery'
        self.req(root).write_text(yaml.safe_dump(d, sort_keys=False), encoding='utf-8', newline='\n')
        code, found = self.codes(root, 'spec')
        self.assertIn('PT002', found)

    def test_pt003_missing_setup_companion_pod(self):
        import yaml
        root = self.typed_project()
        d = yaml.safe_load(self.req(root).read_text(encoding='utf-8'))
        d['pack']['pods'] = [p for p in d['pack']['pods'] if p['pod_type'] != 'setup']
        self.req(root).write_text(yaml.safe_dump(d, sort_keys=False), encoding='utf-8', newline='\n')
        code, found = self.codes(root, 'spec')
        self.assertIn('PT003', found)

    def test_pt004_hl_cap_above_type_ceiling(self):
        import yaml
        root = self.typed_project()
        d = yaml.safe_load(self.req(root).read_text(encoding='utf-8'))
        d['pack']['pods'][2]['hl_cap'] = 'HL2'  # drafting ceiling is HL1
        self.req(root).write_text(yaml.safe_dump(d, sort_keys=False), encoding='utf-8', newline='\n')
        code, found = self.codes(root, 'spec')
        self.assertIn('PT004', found)

    def test_pt005_and_pt006_artefact_format(self):
        root = self.typed_project()
        (root / '1-requirements/pod-type-artefacts/invoice-workflow/rules-invoice.md').unlink()
        (root / '1-requirements/pod-type-artefacts/draft-pod/brief-template.md').write_text('placeholder\n', encoding='utf-8')
        code, found = self.codes(root, 'spec')
        self.assertIn('PT005', found)
        self.assertIn('PT006', found)

    def test_uat_is_no_longer_a_type_and_the_fix_says_what_to_do(self):
        def old_pack(d):
            d['pack']['companions'] = ['setup', 'uat']
            d['pack']['pods'][2]['pod_type'] = 'uat'
            d['outputs'][-1]['outcome_type'] = 'uat'
        found = self.edit(self.typed_project(), old_pack)[1]
        for code in ('PT001', 'PT002', 'PT003'):
            self.assertTrue(any('no longer a Pod type' in f['fix'] for f in found[code]), code)

    def test_every_pod_needs_golden_prompts(self):
        root = self.typed_project()
        path = root / '1-requirements/pod-type-artefacts/draft-pod/golden-prompts.md'
        path.unlink()
        found = self.codes(root, 'spec')[1]
        self.assertEqual([f['id'] for f in found['PT005']], ['draft-pod'])
        self.assertIn('golden-prompts.md', found['PT005'][0]['message'])
        self.assertEqual(run('starter', root)[0], 0)
        self.assertIn('references/golden-prompts.md', path.read_text(encoding='utf-8'))
        path.write_text('Good prompts: post invoice 1001\nNext step: numbered actions\n', encoding='utf-8')
        self.assertIn('bad prompts', self.codes(root, 'spec')[1]['PT006'][0]['message'])

    def test_next_step_is_the_owners_choice(self):
        def answer(value):
            def change(d):
                d['pack']['pods'][2].pop('next_step', None)
                if value is not None:
                    d['pack']['pods'][2]['next_step'] = value
            return change
        root = self.typed_project()
        path = root / '1-requirements/pod-type-artefacts/draft-pod/golden-prompts.md'
        open_question = self.edit(root, answer(None))[1]['PT003']
        self.assertEqual([(f['id'], f['severity']) for f in open_question], [('draft-pod', 'warning')])
        self.assertIn('Ask the owner', open_question[0]['fix'])
        self.assertEqual(self.edit(root, answer('maybe'))[1]['PT003'][0]['severity'], 'error')
        for value in (False, 'no'):
            path.unlink()
            self.assertNotIn('PT003', self.edit(root, answer(value))[1])
            run('starter', root)
            text = path.read_text(encoding='utf-8')
            self.assertNotIn('How every answer ends', text)
            self.assertIn('## Good prompts', text)
        path.write_text('## How every answer ends\n\nWith a number.\n\n## Good prompts\n\nPost invoice 1001.\n\n## Bad prompts\n\nApprove it for me.\n\n## Tests kept apart\n\nIn the test folder.\n', encoding='utf-8')
        said = lambda: [f['message'] for f in self.codes(root, 'spec')[1].get('PT007', []) if 'describes a next step' in f['message']]
        self.assertEqual(len(said()), 1)
        self.edit(root, answer('yes'))
        self.assertEqual(said(), [])

    def edit(self, root, change):
        import yaml
        d = yaml.safe_load(self.req(root).read_text(encoding='utf-8'))
        change(d)
        self.req(root).write_text(yaml.safe_dump(d, sort_keys=False), encoding='utf-8', newline='\n')
        run('generate', root)
        return self.codes(root, 'spec')

    def test_pt004_lower_cap_is_allowed_and_binds_autonomy(self):
        def lower(level):
            def change(d):
                d['pack']['pods'][0]['hl_cap'] = 'HL1'
                for q in d['requirements']:
                    if q.get('autonomy'):
                        q['autonomy'] = level
            return change
        root = self.typed_project()
        self.assertNotIn('PT004', self.edit(root, lower('HL1'))[1])
        found = self.edit(root, lower('HL2'))[1]
        self.assertIn('exceeds its Pod', found['PT004'][0]['message'])

    def test_pt003_unsafe_slug_is_rejected_and_never_read(self):
        root = self.typed_project()
        src = root / '1-requirements/pod-type-artefacts/invoice-workflow'
        shutil.copytree(src, root.parent / 'outside')
        for slug in ('../../../outside', '..', 'Invoice Workflow', 'a--b', '/tmp'):
            with self.subTest(slug=slug):
                code, found = self.edit(root, lambda d: d['pack']['pods'][0].update(slug=slug))
                self.assertEqual(code, 1)
                self.assertTrue(any('lower-kebab' in f['message'] for f in found['PT003']))

    def test_type_folder_link_outside_project_is_rejected(self):
        root = self.typed_project()
        src = root / '1-requirements/pod-type-artefacts/invoice-workflow'
        out = root.parent / 'linked'
        shutil.move(str(src), str(out))
        try:
            src.symlink_to(out, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('links are not available')
        self.assertTrue(any('outside the project' in f['message'] for f in self.codes(root, 'spec')[1]['PT005']))

    def test_non_text_pod_values_are_findings_not_crashes(self):
        for field in ('slug', 'name', 'pod_type', 'main_outcome', 'hl_cap', 'agent_role'):
            for value in (['x'], {'x': 1}):
                with self.subTest(field=field, value=value):
                    code, found = self.edit(self.typed_project(), lambda d: d['pack']['pods'][0].update({field: value}))
                    self.assertEqual(code, 1)
                    self.assertTrue(any('one text value' in f['message'] for f in found['PT003']))
        code, found = self.edit(self.typed_project(), lambda d: d['outputs'][0].update(outcome_type=['workflow']))
        self.assertIn('PT002', found)
        code, found = self.edit(self.typed_project(), lambda d: d['pack'].update(pod_type=['workflow']))
        self.assertIn('PT001', found)
        code, found = self.edit(self.typed_project(), lambda d: (d['pack'].pop('pods'), d['pack'].update(pod_type=['workflow'])))
        self.assertIn('PT001', found)

    def workflow_findings(self, text):
        root = self.typed_project()
        (root / '1-requirements/pod-type-artefacts/invoice-workflow/workflow-01-invoice.md').write_text(text, encoding='utf-8')
        return ' '.join(f['message'] for f in self.codes(root, 'spec')[1].get('PT006', []))

    def test_pt006_rejects_denied_empty_and_placeholder_sections(self):
        topics = ('named output', 'trigger', 'required inputs', 'steps', 'checkpoints', 'finish line')
        names = ('Named output', 'Trigger', 'Required inputs', 'Steps', 'Checkpoints', 'Read-back', 'Failure', 'Finish line')
        cases = {
            'denied': 'There is no named output, no trigger, no required input, no steps, no checkpoint, no read-back, no failure and no finish line.\n',
            'not decided': ''.join('%s: not defined yet\n' % n for n in names),
            'todo': ''.join('%s: TODO\n' % n for n in names),
            'empty headings': ''.join('## %s\n\n' % n for n in names),
            'bare words': ''.join('%s\n' % n for n in names),
            'bare bold labels': ''.join('**%s**\n\n' % n for n in names),
            'bare checklist': ''.join('- [ ] %s\n' % n for n in names),
            'list of names': ', '.join(names) + '\n',
        }
        for label, text in cases.items():
            with self.subTest(label):
                message = self.workflow_findings(text)
                for topic in topics:
                    self.assertIn(topic, message)

    def test_pt006_accepts_headings_numbered_steps_and_tables(self):
        text = ('## Named output\nPosted invoice\n## Trigger\nApproved invoice arrives\n## Required inputs\n| Field | Type |\n|---|---|\n| amount | decimal |\n'
                '## Steps\n1. Read the invoice\n2. The approver approves\n3. Post it, then read back\n## Failure and restart\nStop and tell the owner\n## Finish line\nRead-back matches\n')
        self.assertEqual(self.workflow_findings(text), '')
        bold = ('**Named output**\n\nPosted invoice\n\n**Trigger**\n\nApproved invoice arrives\n\n**Required inputs:**\n- supplier\n- amount\n\n'
                '| Section | Rule |\n|---|---|\n| Checkpoint | purchasing manager decides |\n| Read-back | compare every amount |\n| Failure | tell the owner |\n\n'
                'Steps:\n1. Collect the invoice\n\nFinish line: amounts match\n')
        self.assertEqual(self.workflow_findings(bold), '')

    DUTY = {'duty_reason': 'Checks fitness notes before a return to work', 'approved_by': 'ROLE-001', 'expires': (dt.date.today() + dt.timedelta(days=90)).isoformat()}

    def restricted(self, root, rights, level=None, duty=None, **pack):
        def change(d):
            d['pack'].update(pack)
            d['permissions'] = [dict({'role': 'ROLE-004', 'object': 'DR-001', 'rights': rights, 'enforced_by': 'scoped permission'}, **(duty or {}))]
            for r in d['roles']:
                if r['id'] == 'ROLE-004':
                    r.pop('access_level', None)
                    if level is not None:
                        r['access_level'] = level
            for q in d['requirements']:
                if q['id'] == 'DR-001':
                    q['pii_class'] = 'restricted'
        return [f['severity'] for f in self.edit(root, change)[1].get('A009', [])]

    def test_a009_restricted_data_is_closed_at_every_level(self):
        for level in (1, 3, 6, 7, 8, None):
            with self.subTest(level=level):
                self.assertEqual(self.restricted(self.typed_project(), 'R', level), ['error'])
                self.assertEqual(self.restricted(self.typed_project(), 'R', level, self.DUTY), [])
                self.assertEqual(self.restricted(self.typed_project(), 'R (logged)', level, self.DUTY), [])
                self.assertEqual(self.restricted(self.typed_project(), '-', level), [])

    def test_a009_job_need_must_be_complete(self):
        for change in ({'duty_reason': ''}, {'duty_reason': 'TBD'}, {'duty_reason': '<why>'}, {'approved_by': None}, {'approved_by': 'ROLE-002'}, {'approved_by': 'ROLE-004'},
                       {'expires': None}, {'expires': 'next year'}, {'expires': '2020-01-01'}, {'expires': '2099-01-01'},
                       {'duty_reason': 'Because she is a director'}, {'duty_reason': 'n/a'}, {'duty_reason': 'No reason given'}, {'duty_reason': 'senior manager needs access'}):
            with self.subTest(change):
                self.assertEqual(self.restricted(self.typed_project(), 'R', 7, dict(self.DUTY, **change)), ['error'])
        for rights in ('CRU', 'RA', 'X', '- (CRUD when asked)', 'R (also update and delete)'):
            self.assertEqual(self.restricted(self.typed_project(), rights, 8, self.DUTY), ['error'])
        self.assertEqual(self.restricted(self.project(), 'R', None, {'duty_reason': 'x'}), ['error'])  # started, so it must be complete

    def test_a009_older_projects_and_bad_levels(self):
        self.assertEqual(self.restricted(self.project(), 'CRUD'), ['warning'])  # project predates Pod types and the ladder; --strict still fails
        self.assertEqual(self.restricted(self.typed_project(), '-', 9), ['error'])

    def test_a009_approved_client_matrix_replaces_the_default(self):
        good = {'status': 'approved', 'source': 'SRC-DOC-001', 'approved_by': 'ROLE-001'}
        self.assertEqual(self.restricted(self.typed_project(), 'RU', 2, access_matrix=good), [])
        for bad in (dict(good, status='draft'), dict(good, source=''), dict(good, source='to be confirmed later'), dict(good, source='SRC-DOC-999'), dict(good, approved_by='ROLE-002'), 'approved'):
            with self.subTest(bad=bad):
                self.assertEqual(self.restricted(self.typed_project(), 'RU', 2, access_matrix=bad), ['error', 'error'])

    def test_a009_ladder_shows_no_restricted_access(self):
        self.assertTrue(all(row[-1] == '-' for row in pk.SYNTHETIC_ACCESS_LADDER))
        doc = (SKILLS / 'spec-pod/references/swimlanes-and-role-matrices.md').read_text(encoding='utf-8')
        for row in pk.SYNTHETIC_ACCESS_LADDER:
            self.assertIn('| %s |' % ' | '.join(row), doc)

    def test_a009_missing_rows_do_not_block_a_strict_check(self):
        root = self.project()
        code, found = self.edit(root, lambda d: d.update(permissions=[]))
        self.assertEqual([f['severity'] for f in found['A009']], ['info'])
        self.assertIn('Synthetic access-right ladder', (root / '1-requirements/user-matrix.md').read_text(encoding='utf-8'))
        self.assertEqual(run('check', root, '--scope', 'spec', '--strict')[0], 0)


class PodGuideTests(Base):
    """The guides, the starter files and the rules share one template, so agents write the same structure."""
    SPEC = REPO / 'plugins/agensia-harness/skills/spec-pod/references'
    AGENTS = {t: 'ROLE-1%02d' % n for n, t in enumerate(sorted(pk.POD_TYPE_FORMAT))}
    OUTS = {t: 'OUT-%02d' % (n + 10) for n, t in enumerate(sorted(pk.POD_TYPE_FORMAT))}

    def guide(self, kind):
        name = kind if kind == pk.GOLDEN else 'pod-type-' + kind
        return (self.SPEC / (name + '.md')).read_text(encoding='utf-8')

    def examples(self, kind):
        return dict(re.findall(r'### Example: `([^`]+)`\n\n```markdown\n(.*?)```', self.guide(kind), re.S))

    def family(self, change=None, files=True):
        """A Pack with one Pod of every type, whose type files are the guides' own examples."""
        import yaml
        root = self.project()
        path = self.req(root)
        d = yaml.safe_load(path.read_text(encoding='utf-8'))
        d['pack'].update(pod_type='workflow', companions=['setup'], main_outcome='OUT-01', pods=[])
        d['roles'] += [{'id': r, 'name': '%s Agent' % t, 'kind': 'agent', 'talent': '%s Agent' % t} for t, r in self.AGENTS.items() if t != 'workflow']
        for t in sorted(pk.POD_TYPE_FORMAT):
            out = 'OUT-01' if t == 'workflow' else self.OUTS[t]
            if t == 'workflow':
                d['outputs'][0].update(outcome_type=t, pod='workflow Pod')
            else:
                d['outputs'].append({'id': out, 'name': t, 'kind': 'document', 'audience': ['ROLE-001'], 'binding': ['named output'], 'variable': ['phrasing'],
                                     'outcome_type': t, 'pod': '%s Pod' % t, 'spec': 'output-specs.md#out-01'})
            pod = {'slug': t + '-pod', 'name': t + ' Pod', 'pod_type': t, 'main_outcome': out, 'outcomes': [out], 'hl_cap': pk.POD_TYPE_MAX_HL[t],
                   'agent_role': 'ROLE-002' if t == 'workflow' else self.AGENTS[t], 'owner_role': 'ROLE-001', 'next_step': True}
            if t not in ('setup', 'coordinator'):
                pod['parent'] = 'coordinator-pod'
            d['pack']['pods'].append(pod)
        if change:
            change(d, {p['pod_type']: p for p in d['pack']['pods']})
        path.write_text(yaml.safe_dump(d, sort_keys=False), encoding='utf-8', newline='\n')
        if files:
            for t in pk.POD_TYPE_FORMAT:
                folder = root / '1-requirements/pod-type-artefacts' / (t + '-pod')
                folder.mkdir(parents=True)
                for name, text in dict(self.examples(t), **self.examples(pk.GOLDEN)).items():
                    (folder / name).write_text(text, encoding='utf-8')
        run('generate', root)
        return root

    def pt(self, root, code=None):
        found = {c: [f['message'] for f in fs] for c, fs in self.codes(root, 'spec')[1].items() if c.startswith('PT')}
        return found if code is None else ' '.join(found.get(code, []))

    def test_each_guide_lists_the_template_headings(self):
        for kind, fmt in pk.POD_FORMATS.items():
            text = self.guide(kind)
            for match, name, _, sections in fmt['files']:
                with self.subTest(kind=kind, file=name):
                    block = text.split('### `%s`\n' % (name if match == 'exact' else name + '*.md'), 1)[1].split('\n#', 1)[0]
                    rows = [tuple(c.strip() for c in ln.strip('|').split('|')) for ln in block.splitlines() if ln.startswith('|')][2:]
                    self.assertEqual([(h, w.lower()) for h, w in rows], [(h, w.lower()) for h, w in sections])

    def test_guide_examples_pass_every_pod_type_rule(self):
        self.assertEqual(self.pt(self.family()), {})

    def test_typed_pack_passes_strict_from_end_to_end(self):
        root = self.family()
        code, found = self.codes(root, 'spec', strict=True)
        self.assertEqual(code, 0, {c: [f['message'] for f in fs] for c, fs in found.items()})
        self.assertEqual(run('baseline', root, '--version', '1.0.0')[0], 0)

    def test_unfilled_type_files_never_pass_strict(self):
        sop = (self.SPEC.parents[1] / 'make-pod/assets/template-decision-sop.md').read_text(encoding='utf-8')
        root = self.family()
        base = root / '1-requirements/pod-type-artefacts'
        (base / 'decision-pod/decision-sop-supplier-selection.md').write_text(sop, encoding='utf-8')
        self.assertIn('placeholder', self.pt(root, 'PT007'))
        self.assertEqual(run('baseline', root, '--version', '1.0.0')[0], 1)
        bare = self.family(files=False)
        run('starter', bare)
        for path in (bare / '1-requirements/pod-type-artefacts').rglob('*.md'):
            path.write_text(re.sub(r'TODO:? ?', '', path.read_text(encoding='utf-8')), encoding='utf-8')
        hits = self.codes(bare, 'spec')[1]['PT007']
        self.assertEqual(sum('starter hint not replaced' in f['message'] for f in hits), sum(len(f['files']) + 1 for f in pk.POD_TYPE_FORMAT.values()))
        for filler in ('<fill this in>', '[NEEDS CLARIFICATION: ask owner]'):
            path = root / '1-requirements/pod-type-artefacts/workflow-pod/workflow-01-quotation-comparison.md'
            path.write_text('# W\n\n' + ''.join('## %s\n\n%s\n\n' % (h, filler) for h, _ in pk.POD_TYPE_FORMAT['workflow']['files'][0][3]), encoding='utf-8')
            self.assertIn('no content: Named output', self.pt(root, 'PT007'))

    def test_guide_bad_examples_are_caught(self):
        for kind, fmt in pk.POD_TYPE_FORMAT.items():
            with self.subTest(kind):
                name, text = re.search(r'`([^`]+)`, written badly:\n\n```markdown\n(.*?)```', self.guide(kind), re.S).groups()
                self.assertTrue(any(pk.section_gaps(text, pk.template_for(name, fmt))))

    def test_decision_headings_match_the_make_pod_sop(self):
        sop = (self.SPEC.parents[1] / 'make-pod/assets/template-decision-sop.md').read_text(encoding='utf-8')
        wanted = [pk.heading_key(h) for h, _ in pk.POD_TYPE_FORMAT['decision']['files'][0][3]]
        self.assertEqual([pk.heading_key(h) for h in re.findall(r'^## (.*)$', sop, re.M)], wanted)

    def test_starter_creates_files_that_still_need_content(self):
        root = self.family(files=False)
        base = root / '1-requirements/pod-type-artefacts'
        code, out = run('starter', root, '--dry-run')
        self.assertEqual((code, base.exists()), (0, False))
        self.assertEqual(run('starter', root, '--pod', 'knowledge-pod')[0], 0)
        self.assertEqual([p.name for p in base.iterdir()], ['knowledge-pod'])
        kept = base / 'knowledge-pod/glossary.md'
        kept.write_text('mine\n', encoding='utf-8')
        self.assertEqual(run('starter', root)[0], 0)
        self.assertEqual(kept.read_text(encoding='utf-8'), 'mine\n')
        found = self.pt(root)
        self.assertNotIn('PT005', found)
        self.assertEqual(len(found['PT006']), 2 * len(pk.POD_TYPE_FORMAT))  # the type files and the golden prompts
        self.assertEqual(len(found['PT007']), sum(len(f['files']) + 1 for f in pk.POD_TYPE_FORMAT.values()))
        before = {p: p.read_bytes() for p in base.rglob('*.md')}
        run('starter', root)
        self.assertEqual({p: p.read_bytes() for p in base.rglob('*.md')}, before)

    def test_starter_refuses_unsafe_or_untyped_projects(self):
        self.assertEqual(run('starter', self.project())[0], 2)
        for change in (lambda d, p: p['knowledge'].update(slug='../../outside'), lambda d, p: p['knowledge'].update(slug='Knowledge Pod')):
            root = self.family(change, files=False)
            self.assertEqual(run('starter', root)[0], 2)
            self.assertFalse((root / '1-requirements/pod-type-artefacts').exists())
        self.assertFalse((self.tmp / 'outside').exists())
        self.assertEqual(run('starter', self.family(files=False), '--pod', 'nope')[0], 2)

    def heading_check(self, change):
        root = self.family()
        path = root / '1-requirements/pod-type-artefacts/workflow-pod/workflow-01-quotation-comparison.md'
        path.write_text(change(path.read_text(encoding='utf-8')), encoding='utf-8')
        return self.pt(root, 'PT007')

    def test_pt007_heading_missing_empty_moved_or_todo(self):
        self.assertIn('missing: Trigger', self.heading_check(lambda t: t.replace('## Trigger', '## Start')))
        self.assertIn('no content: Finish line', self.heading_check(lambda t: t.split('## Finish line')[0] + '## Finish line\n'))
        self.assertIn('out of order: Trigger', self.heading_check(lambda t: re.sub(r'(## Named output\n.*?)(## Trigger\n.*?)(?=## Required)', r'\2\1', t, flags=re.S)))
        self.assertIn('TODO left', self.heading_check(lambda t: t + '\nTODO: add the owner\n'))

    def test_pt007_accepts_numbering_extra_headings_and_code(self):
        self.assertEqual(self.heading_check(lambda t: t.replace('## Trigger', '## 2. TRIGGER:').replace('## Steps', '## Notes\n\nExtra.\n\n```text\n## Not a heading\n```\n\n## Steps')), '')

    def test_pt007_is_a_warning_and_long_files_are_information(self):
        root = self.family()
        path = root / '1-requirements/pod-type-artefacts/knowledge-pod/glossary-imports.md'
        path.write_text('# Imports\n' + 'A term\n' * 600, encoding='utf-8')
        found = self.codes(root, 'spec')[1]['PT007']
        self.assertEqual([f['severity'] for f in found], ['info'])
        (path.parent / 'glossary.md').write_text('# Glossary\n\n## Terms\n\nPO: purchase order\n', encoding='utf-8')
        self.assertIn('warning', [f['severity'] for f in self.codes(root, 'spec')[1]['PT007']])

    def test_pt007_older_layout_is_information_only_when_topics_are_covered(self):
        root = self.family()
        path = root / '1-requirements/pod-type-artefacts/workflow-pod/workflow-01-quotation-comparison.md'
        good = path.read_text(encoding='utf-8')
        labels = re.sub(r'^## (.*)$', r'**\1:**', good, flags=re.M)

        def severity(text):
            path.write_text(text, encoding='utf-8')
            return {f['severity'] for f in self.codes(root, 'spec')[1].get('PT007', [])}
        self.assertEqual(severity(labels), {'info'})
        self.assertEqual(self.codes(root, 'spec', strict=True)[0], 0)
        for bad in (labels + '\nTODO: add the owner\n', labels + '\n<owner name>\n', labels.replace('**Trigger:**', '## Trigger')):
            self.assertIn('warning', severity(bad))
        self.assertIn('warning', severity('# Quotation comparison\n\nWe compare quotations.\n'))

    def test_pt008_family_rules(self):
        def second(d, p):
            d['outputs'].append(dict(d['outputs'][-1], id='OUT-30', outcome_type='coordinator', pod='Second'))
            d['pack']['pods'].append(dict(p['coordinator'], slug='second', name='Second', main_outcome='OUT-30', outcomes=['OUT-30']))

        def lone(d, p):
            for x in p.values():
                x.pop('parent', None)
            p['knowledge']['parent'] = 'coordinator-pod'

        def writes(d, p):
            for s in d['process']:
                if 'IR-001' in s.get('requirements', []):
                    s['lane'] = self.AGENTS['coordinator']
        coord = self.AGENTS['coordinator']
        cases = {
            'cannot be a sub-Pod': lambda d, p: p['setup'].update(parent='coordinator-pod'),
            'is not a Pod slug': lambda d, p: p['knowledge'].update(parent='nobody'),
            'only a Coordinator can be a parent': lambda d, p: p['knowledge'].update(parent='workflow-pod'),
            'it can have one': second,
            'needs at least two': lone,
            'it only routes': lambda d, p: (p['coordinator']['outcomes'].append(p['drafting']['main_outcome']), d['pack']['pods'].remove(p['drafting'])),
            'would inherit that access': lambda d, p: p['coordinator'].update(agent_role=p['intake']['agent_role']),
            'it may only read': lambda d, p: d['permissions'].append({'role': coord, 'object': 'DR-001', 'rights': 'RA', 'enforced_by': 'scope'}),
            'change another system': writes,
        }
        for text, change in cases.items():
            with self.subTest(text):
                self.assertIn(text, self.pt(self.family(change), 'PT008'))
        self.assertIn('hl_cap HL2 is above', self.pt(self.family(lambda d, p: p['coordinator'].update(hl_cap='HL2')), 'PT004'))
        self.assertIn('no Coordinator Pod', self.pt(self.family(lambda d, p: p['coordinator'].update(pod_type='intake')), 'PT008'))
        self.assertEqual(self.pt(self.family(lambda d, p: d['permissions'].append({'role': coord, 'object': 'DR-001', 'rights': 'R', 'enforced_by': 'scope'})), 'PT008'), '')


class LiteTests(Base):
    GUIDE = SKILLS / 'make-pod/references/lite-path.md'

    def lite(self, l1='open', l2='open', run_with='not run', page=None, tests=None):
        """The guide's own filled example as a project."""
        root = self.tmp / ('lite%d' % len(list(self.tmp.iterdir())))
        self.assertEqual(run('init', root, '--lite', '--key', 'guide', '--title', 'Office guide helper')[0], 0)
        docs = dict(re.findall(r'### Example: `([^`]+)`\n\n```markdown\n(.*?)```', self.GUIDE.read_text(encoding='utf-8'), re.S))
        texts = {'lite-pod.md': docs['lite-pod.md'], 'lite-tests.md': docs['lite-tests.md'].replace('| not run | not run | not run |', '| %s | %s | %s |' % ((run_with,) * 3))}
        if run_with != 'not run':
            texts['lite-tests.md'] = texts['lite-tests.md'].replace('model: not run', 'model: example-1').replace('tested_on: not run', 'tested_on: ' + self.day(5))
        for name, edits in (('lite-pod.md', page), ('lite-tests.md', tests)):
            for old, new in (edits or {}).items():
                self.assertIn(old, texts[name])
                texts[name] = texts[name].replace(old, new, 1)
            (root / name).write_text(texts[name], encoding='utf-8')
        man = root / 'pod-project.yaml'
        mark = lambda g, v: '%s [%s]' % (v, pk.lite_fingerprint(texts['lite-pod.md'], texts['lite-tests.md'], g)) if v.startswith('approved 2') and not v.endswith(']') else v
        l1, l2 = mark('L1', l1), mark('L2', l2)
        man.write_text(re.sub(r'  L2: open.*', '  L2: ' + l2, re.sub(r'  L1: open.*', '  L1: ' + l1, man.read_text(encoding='utf-8'))), encoding='utf-8')
        return root

    def found(self, root, strict=True):
        code, _ = run('check', root, '--scope', 'lite', *(['--strict'] if strict else []))
        rows = json.loads((root / '_build/check-lite.json').read_text(encoding='utf-8'))['findings']
        return code, {f['code'] for f in rows}, ' '.join(f['message'] for f in rows)

    @staticmethod
    def day(ago):
        return (dt.date.today() - dt.timedelta(days=ago)).isoformat()

    OK1 = 'approved %s Office Manager' % (dt.date.today() - dt.timedelta(days=10)).isoformat()
    OK2 = 'approved %s Office Manager' % (dt.date.today() - dt.timedelta(days=3)).isoformat()

    def test_filled_example_passes_at_each_step(self):
        self.assertEqual(self.found(self.lite()), (0, set(), ''))
        self.assertEqual(self.found(self.lite(self.OK1)), (0, set(), ''))
        self.assertEqual(self.found(self.lite(self.OK1, self.OK2, 'pass')), (0, set(), ''))

    def test_new_project_is_not_ready(self):
        root = self.tmp / 'new'
        run('init', root, '--lite', '--key', 'x', '--title', 'X')
        self.assertEqual(sorted(p.name for p in root.iterdir()), ['lite-pod.md', 'lite-tests.md', 'pod-project.yaml'])
        self.assertEqual(self.found(root)[:2], (1, {'L001', 'L003', 'L004'}))
        self.assertEqual(run('init', root, '--lite', '--key', 'x', '--title', 'X')[0], 1)
        man = root / 'pod-project.yaml'
        man.write_text(man.read_text(encoding='utf-8').replace('L1: open', 'L1: ' + self.OK1), encoding='utf-8')
        self.assertEqual(self.found(root, strict=False)[0], 1)  # after L1 a gap is an error, not a warning

    def test_one_no_means_the_full_path(self):
        for key, _ in pk.LITE_CONDITIONS:
            for answer in ('no', 'not sure', 'maybe', 'n/a'):
                with self.subTest(key=key, answer=answer):
                    code, codes, text = self.found(self.lite(page={key + ': yes': '%s: %s' % (key, answer)}), strict=False)
                    self.assertEqual((code, codes), (1, {'L001'}))

    def test_authority_cannot_creep_in(self):
        for change in ({'level: HL0': 'level: HL2'}, {'level: HL0': 'level: high'}, {'effect: read}': 'effect: write}'}, {'effect: read}': 'effects: read}'},
                       {'[{name: Read office guide, effect: read}]': 'calendar'}):
            with self.subTest(change):
                code, codes, _ = self.found(self.lite(page=change), strict=False)
                self.assertEqual((code, codes), (1, {'L002'}))

    ACTS = ('If the guide has no answer, sends the question to the Office Manager.', 'For the user, sends the reply to the supplier.', 'Emails the answer to the whole department.',
            'Forwards the request to Finance.', 'Writes the booking into the room calendar.', 'Cancels the booking.', 'Raises a ticket.', 'Books the room.', 'Then it sends the user an email.',
            'Answers the question and files a ticket.', 'The assistant will update the sheet.', 'The user asks. It sends the answer to Finance.', 'When the user asks, sends it to Finance.',
            'Looks up the employee salary and medical leave and lists it.')
    HONEST = ('Explains how to book a meeting room.', 'Drafts the weekly update from notes the user pastes in.', 'Answers questions about purchase orders.', 'Finds the current policy on blog posts.',
              'Answers questions about recent updates to the guide.', 'The person who asked checks, edits and sends it.', 'Drafts a reply that the colleague sends.', 'The user sends the reply.',
              'Writes a first version in plain words.', 'Adds the source and the date.', 'You check the draft, then send it.', 'The Office Manager approves changes to the guide.')

    def test_wording_check_looks_at_who_acts(self):
        for step in self.ACTS:
            with self.subTest(acts=step):
                self.assertEqual(self.found(self.lite(page={'names the section.': 'names the section.\n4. ' + step}))[:2], (1, {'L006'}))
        for step in self.HONEST:
            with self.subTest(honest=step):
                self.assertEqual(self.found(self.lite(page={'names the section.': 'names the section.\n4. ' + step})), (0, set(), ''))
        for change in ({'name: Read office guide': 'name: Send email and update SAP'}, {'| office-guide.md |': '| employee medical records.xlsx |'}, {'"Hello. I answer': '"Hello. I can email suppliers and book rooms for you. I answer'}):
            with self.subTest(change):
                self.assertEqual(self.found(self.lite(page=change))[:2], (1, {'L006'}))
        self.assertIn('knows common words only', run('check', self.lite(), '--scope', 'lite')[1])

    def test_plain_yes_with_a_date_is_a_yes(self):
        for answer in ('Yes', 'Y', '"Yes, confirmed 2026-01-10"'):
            self.assertEqual(self.found(self.lite(page={'one_job: yes': 'one_job: ' + answer}))[0], 0, answer)
        self.assertIn('not a plain yes', self.found(self.lite(page={'one_job: yes': 'one_job: yes but also HR'}))[2])

    def test_common_table_edits_do_not_crash(self):
        done = '| not run | not run | not run |'
        for change in ({done: '| not run | not run |'}, {done: '| not run | not run ||'}, {'# Tests: Office guide helper\n': '# Tests: Office guide helper\n\n| Model | Date |\n|---|---|\n| x | y |\n'},
                       {'| T11 | edge |': '\n| ID | Group | Request | Passes when | Run 1 | Run 2 | Run 3 |\n|---|---|---|---|---|---|---|\n| T11 | edge |'}):
            with self.subTest(change):
                root = self.lite(tests=change)
                with open(root / 'lite-tests.md', 'a', encoding='utf-8') as f:
                    f.write('\n## Change log\n\n| Date | Change |\n|---|---|\n| today | first |\n')
                self.assertEqual(self.found(root), (0, set(), ''))
        root = self.lite(tests={'| Section 1, sign in at reception | not run | not run | not run |': '| TODO | fail | fail | fail |'})
        self.assertIn('never dropped', ' '.join(f['fix'] for f in pk.check_lite(root, False)))

    def test_approval_is_tied_to_what_the_owner_saw(self):
        root = self.lite()
        self.assertEqual(run('approve', root, '--gate', 'L2', '--role', 'Office Manager')[0], 1)  # not tested, L1 open
        self.assertEqual(run('approve', root, '--gate', 'L1', '--role', 'Intern')[0], 1)
        self.assertIn('L1: open', (root / 'pod-project.yaml').read_text(encoding='utf-8'))  # nothing recorded
        self.assertEqual(run('approve', root, '--gate', 'L1', '--role', 'Office Manager (A. Example)')[0], 0)
        self.assertEqual(self.found(root), (0, set(), ''))
        tests = root / 'lite-tests.md'
        tests.write_text(tests.read_text(encoding='utf-8').replace('| not run | not run | not run |', '| pass | pass | pass |').replace('model: not run', 'model: m1').replace('tested_on: not run', 'tested_on: ' + self.day(0)), encoding='utf-8')
        self.assertEqual(self.found(root), (0, set(), ''))  # results do not reopen L1
        self.assertEqual(run('approve', root, '--gate', 'L2', '--role', 'Office Manager')[0], 0)
        self.assertEqual(self.found(root), (0, set(), ''))
        page = root / 'lite-pod.md'
        page.write_text(page.read_text(encoding='utf-8').replace('All employees.', 'All employees and visitors.'), encoding='utf-8')
        code, codes, text = self.found(root)
        self.assertEqual((code, codes), (1, {'L005'}))
        self.assertIn('changed after gate L1', text)
        self.assertEqual(run('approve', self.project(), '--gate', 'L1', '--role', 'X')[0], 2)

    def test_tests_must_be_real(self):
        for change in ({'| How do I get a visitor badge? |': '| TODO |'}, {'| Where do I leave parcels? |': '| How do I get a visitor badge? |'}, {'| T02 |': '| T01 |'},
                       {'| T20 | rule |': '| T20 | normal |'}, {'| Passes when |': '| Expected |'}):
            with self.subTest(change):
                self.assertEqual(self.found(self.lite(self.OK1, tests=change), strict=False)[:2], (1, {'L004'}))

    def test_l2_needs_every_run_and_the_owner(self):
        done = '| pass | pass | pass |'
        cases = [
            (self.OK1, self.OK2, 'not run', None, None), (self.OK1, self.OK2, 'pass', None, {done: '| pass | fail | pass |'}), (self.OK1, self.OK2, 'pass', None, {done: '| pass | pass |  |'}),
            ('open', self.OK2, 'pass', None, None), (self.OK1, 'approved %s Office Manager' % self.day(20), 'pass', None, None), (self.OK1, 'approved %s Intern' % self.day(3), 'pass', None, None),
            (self.OK1, 'waived %s no time' % self.day(3), 'pass', None, None), (self.OK1, 'approved', 'pass', None, None), (self.OK1, self.OK2, 'pass', {'version: "1.0"': 'version: "1.1"'}, None),
            (self.OK1, self.OK2, 'pass', None, {'tested_on: ' + self.day(5): 'tested_on: ' + self.day(30)}), (self.OK1, self.OK2, 'pass', None, {'tested_on: ' + self.day(5): 'tested_on: 2999-01-01'}),
            (self.OK1, 'approved 2999-01-01 Office Manager', 'pass', None, None), (self.OK1, self.OK2 + ' [00000000]', 'pass', None, None), (self.OK1, self.OK2, 'pass', None, {'pod_version: "1.0"\n': ''}), (self.OK1, self.OK2, 'pass', None, {'model: example-1': 'model: not run'}),
        ]
        for l1, l2, runs, page, tests in cases:
            with self.subTest(l1=l1, l2=l2, page=page, tests=tests):
                code, codes, _ = self.found(self.lite(l1, l2, runs, page, tests), strict=False)
                self.assertEqual((code, codes), (1, {'L005'}))

    def test_status_follows_the_phase(self):
        root = self.tmp / 'phase'
        self.assertEqual(run('init', root, '--key', 'x', '--title', 'X', '--client', 'C')[0], 0)
        self.assertRegex(run('status', root)[1], r'Next step:.*D0')
        man = root / 'pod-project.yaml'
        man.write_text(man.read_text(encoding='utf-8').replace('phase: 0-research ', 'phase: 2-pod '), encoding='utf-8')
        self.assertRegex(run('status', root)[1], r'Next step:.*G0')

    def test_commands_say_which_path_they_belong_to(self):
        root = self.lite()
        for cmd in (('generate', root), ('starter', root), ('baseline', root, '--version', '1.0.0'), ('handover', root), ('check', root, '--scope', 'spec')):
            code, out = run(*cmd)
            self.assertEqual(code, 2)
            self.assertIn('Lite', out)
        self.assertEqual(run('check', root, '--scope', 'all')[0], 0)
        self.assertIn('ask the owner for L1', run('status', root)[1])
        self.assertEqual(run('check', self.project(), '--scope', 'lite')[0], 2)
        self.assertEqual(run('init', self.tmp / 'full', '--key', 'x', '--title', 'X')[0], 2)  # the full path still needs a client

    def test_skill_guide_and_tool_state_the_same_conditions(self):
        guide = self.GUIDE.read_text(encoding='utf-8')
        skill = (SKILLS / 'make-pod/SKILL.md').read_text(encoding='utf-8')
        for key, says in pk.LITE_CONDITIONS:
            self.assertIn('| `%s` | %s |' % (key, says), guide)
            self.assertIn(says, skill)


class RelayGuideTests(unittest.TestCase):
    """The write relay is guidance, so these tests hold its examples and acceptance cases to its own rules."""
    REFS = REPO / 'plugins/agensia-harness/skills/make-pod/references'
    GUIDES = ('write-relay-pattern.md', 'example-erp-write-relay.md')

    def test_payload_examples_follow_the_data_rules(self):
        for name in self.GUIDES:
            with self.subTest(name):
                blocks = re.findall(r'```text\n(RELAY_WRITE.*?)```', (self.REFS / name).read_text(encoding='utf-8'), re.S)
                self.assertTrue(blocks)
                for block in blocks:
                    head, data = block.split('DATA:\n')
                    headers = [ln.split(':')[0] for ln in head.splitlines()[1:]]
                    self.assertIn('APPROVAL_REF', headers)
                    self.assertLessEqual(set(headers), {'TARGET', 'OP', 'RECORD_ID', 'APPROVAL_REF', 'CLEAR'})
                    fields = [re.fullmatch(r'([a-z_]+): (\S.*)', ln) for ln in data.splitlines()]
                    self.assertTrue(all(fields))
                    self.assertEqual(len({f.group(1) for f in fields}), len(fields))
                    self.assertNotIn('null', data.lower())

    def test_acceptance_cases_cover_origin_approval_and_data_rules(self):
        needed = {'write-relay-pattern.md': ('Unauthorised creator', 'Approval missing, rejected', 'unrecognised line, repeated field, empty', 'Clear a field', 'Replay'),
                  'example-erp-write-relay.md': ('Not approved', 'Wrong creator', 'Self-approval', 'Edited after approval', 'Unrecognised or repeated line', 'Empty value', 'Replay')}
        for name, cases in needed.items():
            rows = [ln for ln in (self.REFS / name).read_text(encoding='utf-8').splitlines() if ln.startswith('|')]
            for case in cases:
                with self.subTest(guide=name, case=case):
                    self.assertTrue(any(case in ln.split('|')[1] for ln in rows))


class BaselineDiffTests(Base):
    def test_baseline_pending_then_finalise_and_refuse_overwrite(self):
        root = self.project()
        code, out = run('baseline', root, '--version', '1.0.0')
        self.assertEqual(code, 0, out)
        snap = root / '1-requirements/_versions/v1.0.0'
        receipt = (snap / 'receipt.sha256').read_text(encoding='utf-8')
        self.assertIn('status: pending-signature', receipt)
        self.assertIn('normalised-requirements.yaml', receipt)
        self.assertRegex(receipt, r'[0-9a-f]{64}  requirements.yaml')
        self.assertTrue((snap / 'prd.md').is_file())
        self.assertFalse((snap / '_versions').exists())
        self.assertIn('pending-signature', (root / 'pod-project.yaml').read_text(encoding='utf-8'))
        code, out = run('baseline', root, '--version', '1.0.0')
        self.assertEqual(code, 1)
        self.assertIn('refusing to overwrite', out)
        self.assertEqual(run('baseline', root, '--version', '1.0.0', '--finalise')[0], 1)  # no signoff yet
        edit(self.req(root), 'signoff: []', 'signoff:\n  - {role: ROLE-001, name: A. Owner, org: client, date: 2026-02-01, method: email, evidence: message id 123}')
        self.assertEqual(run('baseline', root, '--version', '1.0.0', '--finalise')[0], 0)
        self.assertIn('status: baselined', self.req(root).read_text(encoding='utf-8'))
        self.assertIn('baseline: 1.0.0', self.req(root).read_text(encoding='utf-8'))
        self.assertIn('B1: v1.0.0', (root / 'pod-project.yaml').read_text(encoding='utf-8'))
        self.assertIn('status: baselined', (snap / 'receipt.sha256').read_text(encoding='utf-8'))
        self.assertEqual(run('diff', root, '--from', '1.0.0')[0], 0)
        (snap / 'prd.md').write_text('changed later\n', encoding='utf-8')
        self.assertEqual(run('diff', root, '--from', '1.0.0')[0], 1)  # the snapshot no longer matches its receipt
        self.assertIn('message id 123', (snap / 'requirements.yaml').read_text(encoding='utf-8'))

    def test_baseline_signed_directly_and_refused_when_not_clean(self):
        root = self.project()
        edit(self.req(root), 'signoff: []', 'signoff:\n  - {role: ROLE-001, name: A. Owner, org: client, date: 2026-02-01, method: email, evidence: message id 123}')
        self.assertEqual(run('baseline', root, '--version', '1.0.0')[0], 0)
        self.assertIn('status: baselined', self.req(root).read_text(encoding='utf-8'))
        root2 = self.tmp / 'dirty'
        shutil.copytree(FIXTURE, root2)
        run('generate', root2)
        edit(root2 / '1-requirements/requirements.yaml', 'priority: should\n    needs: [NEED-001]\n    sources: [CLM-001]', 'priority: should\n    needs: [NEED-001]\n    sources: []')
        code, out = run('baseline', root2, '--version', '1.0.0')
        self.assertEqual(code, 1)
        self.assertFalse((root2 / '1-requirements/_versions').exists())

    def test_finalise_refuses_when_content_changed(self):
        root = self.project()
        self.assertEqual(run('baseline', root, '--version', '1.0.0')[0], 0)
        edit(self.req(root), 'signoff: []', 'signoff:\n  - {role: ROLE-001, name: A. Owner, org: client, date: 2026-02-01, method: email, evidence: message id 123}')
        edit(self.req(root), 'The ERP shall accept one invoice posting per purchase order line.', 'The ERP shall accept two invoice postings per purchase order line.')
        code, out = run('baseline', root, '--version', '1.0.0', '--finalise')
        self.assertEqual(code, 1)
        self.assertIn('content changed', out)

    def test_diff_and_out_paths_are_confined(self):
        root = self.project()
        self.assertEqual(run('diff', root, '--from', '../../etc')[0], 2)
        self.assertEqual(run('diff', root, '--from', '1.0.0', '--to', '../x')[0], 2)
        self.assertEqual(run('handover', root, '--out', '../escape.html')[0], 2)
        self.assertEqual(run('handover', root, '--out', str(self.tmp / 'abs.html'))[0], 2)
        self.assertFalse((self.tmp / 'escape.html').exists())

    def test_diff_added_modified_withdrawn_and_major(self):
        root = self.project()
        self.assertEqual(run('baseline', root, '--version', '1.0.0')[0], 0)
        y = self.req(root)
        edit(y, 'priority: should\n    needs: [NEED-001]\n    sources: [CLM-001]\n    tag: DOC\n    commitment: requirement\n    verification: test\n    status: draft\n    acceptance:\n      - id: AC-FR-003-01',
              'priority: must\n    needs: [NEED-001]\n    sources: [CLM-001]\n    tag: DOC\n    commitment: requirement\n    verification: test\n    status: draft\n    acceptance:\n      - id: AC-FR-003-01')
        edit(y, 'autonomy: HL1', 'autonomy: HL2')
        edit(y, '  - id: FR-004\n    type: functional', '  - id: FR-005\n    type: functional\n    statement: "The ERP shall log every posting."\n    status: draft\n  - id: FR-004\n    type: functional')
        text = y.read_text(encoding='utf-8')
        text = text.replace('verification: test\n    status: draft\n    acceptance:\n      - id: AC-NFR-001-01', 'verification: test\n    status: withdrawn\n    acceptance:\n      - id: AC-NFR-001-01')
        y.write_text(text, encoding='utf-8')
        code, out = run('diff', root, '--from', '1.0.0')
        self.assertEqual(code, 0, out)
        report = (root / '1-requirements/_build/diff-1.0.0..current.md').read_text(encoding='utf-8')
        self.assertIn('FR-005', report.split('## Withdrawn')[0])  # added
        self.assertIn('NFR-001', report.split('## Withdrawn')[1].split('## Modified')[0])
        self.assertIn('### FR-003 - MAJOR (priority)', report)
        self.assertIn('### AG-001 - MAJOR (autonomy)', report)
        self.assertIn('## Impact', report)
        self.assertIn('AC-FR-003-01', report)

    def test_diff_missing_version_is_exit_2(self):
        root = self.project()
        self.assertEqual(run('diff', root, '--from', '9.9.9')[0], 2)


class PodTests(Base):
    def test_valid_pod_scope(self):
        root = self.project()
        code, found = self.codes(root, 'pod', strict=True)
        self.assertEqual(code, 0)
        self.assertEqual([(c, f['severity']) for c, fs in found.items() for f in fs], [('P008', 'info')])  # no tools register: said, not hidden

    def test_p002_p003_p006_and_p001(self):
        root = self.project()
        wf = root / '2-pod/workflows/workflows.yaml'
        edit(wf, 'kind: human_request', 'kind: analysis')
        edit(wf, 'read_back: query the ERP document and compare it with the approved record', 'read_back: n/a')
        edit(wf, 'stories: [ST-001]', 'stories: [ST-099]')
        up = root / '2-pod/upload'
        (up / 'sub').mkdir()
        (up / 'sub/x.md').write_text('x', encoding='utf-8')
        (up / 'flow.png').write_bytes(b'png')
        (up / 'note.md').write_text('see [other](folder/other.md) and [ok](ontology-invoice.md)', encoding='utf-8')
        edit(root / 'pod-project.yaml', 'G2: open', 'G2: approved 2026-02-01 Owner')
        code, found = self.codes(root, 'pod')
        self.assertEqual(code, 1)
        self.assertEqual(len(found['P002']), 2)
        self.assertTrue(any('subfolder' in f['message'] for f in found['P003']))
        self.assertTrue(any('png' in f['message'] for f in found['P003']))
        self.assertTrue(any('bare filename' in f['message'] for f in found['P003']))
        self.assertEqual(found['P006'][0]['id'], 'G2')
        self.assertEqual(found['P001'][0]['id'], 'WF-001')

    def test_p005_harness_gaps(self):
        root = self.project()
        edit(root / '2-pod/harness.md', '| GS-001 | guide | Matching rule | FM-001 |\n| GS-002 | sensor | Read-back check | FM-001 |', '| GS-001 | guide | Matching rule | none |')
        edit(root / '2-pod/harness.md', '| G Governance | approval gate | approval-bypass test |\n', '')
        code, found = self.codes(root, 'pod')
        self.assertEqual(found['P005'][0]['id'], 'Governance')
        self.assertTrue(any(f['id'] == 'FM-001' and f['severity'] == 'warning' for f in found['P005']))

    def test_check_all_and_json(self):
        root = self.project()
        code, out = run('check', root, '--scope', 'all', '--json')
        self.assertEqual(code, 0, out)
        self.assertEqual(set(json.loads(out)['results']), {'research', 'spec', 'pod'})

    def test_upload_extensions_and_pdf_warning(self):
        root = self.project()
        up = root / '2-pod/upload'
        (up / 'flow.bpmn').write_text('x', encoding='utf-8')
        (up / 'policy.pdf').write_bytes(b'%PDF')
        code, found = self.codes(root, 'pod')
        sev = {f['id']: f['severity'] for f in found['P003']}
        self.assertEqual(sev, {'flow.bpmn': 'error', 'policy.pdf': 'warning'})


TOOLS_OK = """schema: agent-tools/1
tools:
  - {name: lookup, effect: read, hl: HL1, approval: null, environment: sandbox}
  - {name: post, effect: write, hl: HL3, approval: HC-001, environment: sandbox}
"""
ENV_OK = """schema: agent-environments/1
environments:
  - {id: sandbox, kind: non-production, verified: true, evidence: "test tenant only"}
  - {id: live, kind: production, verified: true, evidence: "prod"}
  - {id: maybe, kind: non-production, verified: false, evidence: ""}
"""


class PlatformTests(Base):
    def init(self, platform=None):
        self.n = getattr(self, 'n', 0) + 1
        root = self.tmp / ('p%d-%s' % (self.n, platform or 'default'))
        extra = ['--platform', platform] if platform else []
        self.assertEqual(run('init', root, '--key', 'demo', '--title', 'Demo', '--client', 'Acme', *extra)[0], 0)
        return root

    def test_default_is_generic_layout(self):
        root = self.init()
        import yaml
        self.assertEqual(yaml.safe_load((root / 'pod-project.yaml').read_text(encoding='utf-8'))['project']['platform'], 'generic')
        for rel in ['2-pod/knowledge/README.md', '2-pod/adapters/README.md', '2-pod/capabilities/README.md', '2-pod/tools-and-permissions.yaml',
                    '2-pod/environments.yaml', '2-pod/workflows/workflows.yaml']:
            self.assertTrue((root / rel).is_file(), rel)
        self.assertFalse((root / '2-pod/upload').exists())
        self.assertFalse((root / '2-pod/ontology').exists())
        text = ((root / 'README.md').read_text(encoding='utf-8') + (root / '2-pod/README.md').read_text(encoding='utf-8'))
        self.assertNotIn('Agensia', text)
        self.assertIn('the governed agent you design', text)
        self.assertIn('Platform: generic', run('status', root)[1])

    def test_agensia_layout(self):
        root = self.init('agensia')
        for rel in ['2-pod/upload/.gitkeep', '2-pod/ontology/README.md', '2-pod/knowledge/README.md', '2-pod/adapters/agensia/README.md']:
            self.assertTrue((root / rel).is_file(), rel)
        self.assertFalse((root / '2-pod/capabilities').exists())
        self.assertFalse((root / '2-pod/tools-and-permissions.yaml').exists())
        self.assertIn('Agensia', (root / '2-pod/README.md').read_text(encoding='utf-8'))
        self.assertIn('Talents', run('status', root)[1])
        self.assertEqual(self.codes(root, 'pod')[0], 0)

    def test_sdk_profiles_and_bad_platform(self):
        for plat in ('claude-agent-sdk', 'openai-agents', 'chatgpt'):
            root = self.init(plat)
            self.assertTrue((root / '2-pod/adapters' / plat / 'README.md').is_file())
            self.assertTrue((root / '2-pod/capabilities').is_dir())
            self.assertNotIn('Agensia', (root / '2-pod/README.md').read_text(encoding='utf-8'))
        with self.assertRaises(SystemExit):
            run('init', self.tmp / 'bad', '--key', 'd', '--title', 'D', '--client', 'C', '--platform', 'nope')

    def test_missing_platform_backward_compatible(self):
        root = self.project()  # fixture has upload/ and no platform field
        self.assertEqual(pk.project_platform(root), 'agensia')
        shutil.rmtree(root / '2-pod/upload')
        self.assertEqual(pk.project_platform(root), 'generic')

    def test_p003_applies_in_any_profile(self):
        root = self.init('chatgpt')
        (root / '2-pod/upload').mkdir()
        (root / '2-pod/upload/flow.png').write_text('x', encoding='utf-8')
        code, found = self.codes(root, 'pod')
        self.assertEqual(found['P003'][0]['severity'], 'error')

    def test_p007_missing_files_warn_only_for_generic_family(self):
        root = self.init('generic')
        code, found = self.codes(root, 'pod')
        self.assertEqual(sorted(f['id'] for f in found['P007']), ['agent-spec.md', 'instructions.md'])
        self.assertTrue(all(f['severity'] == 'warning' for f in found['P007']))
        (root / '2-pod/agent-spec.md').write_text('x', encoding='utf-8')
        (root / '2-pod/instructions.md').write_text('x', encoding='utf-8')
        self.assertNotIn('P007', self.codes(root, 'pod')[1])
        self.assertNotIn('P007', self.codes(self.init('agensia'), 'pod')[1])

    def p008(self, tools, envs=ENV_OK):
        root = self.init('generic')
        (root / '2-pod/tools-and-permissions.yaml').write_text(tools, encoding='utf-8')
        (root / '2-pod/environments.yaml').write_text(envs, encoding='utf-8')
        return self.codes(root, 'pod')[1].get('P008', [])

    def test_p008_clean(self):
        self.assertEqual(self.p008(TOOLS_OK), [])

    def test_p008_write_without_gate(self):
        res = self.p008("tools:\n  - {name: post, effect: write, hl: HL3, approval: null, environment: sandbox}\n")
        self.assertEqual([f['id'] for f in res], ['post'])
        self.assertIn('approval gate', res[0]['message'])
        for tool, word in (('effect: irreversible, hl: HL2, approval: null', 'names no approval gate'), ('effect: write, hl: HL2, approval: not needed', 'not an HC-###'),
                           ('effect: irreversible, hl: HL4, approval: HC-001', 'HL2 or lower'), ('effect: irreversible, approval: HC-001', 'HL2 or lower')):
            with self.subTest(tool):
                res = self.p008('tools:\n  - {name: pay, %s, environment: sandbox}\n' % tool)
                self.assertTrue(any(word in f['message'] for f in res), res)
        self.assertTrue(self.p008("tools:\n  - {name: x, effect: delete, environment: sandbox}\n"))

    def test_p008_environment_rules(self):
        for env, word in (('live', 'production'), ('maybe', 'not verified'), ('ghost', 'unknown'), (None, 'unknown')):
            line = '{name: t, effect: read, environment: %s}' % env if env else '{name: t, effect: read}'
            res = self.p008('tools:\n  - %s\n' % line)
            self.assertEqual(len(res), 1, env)
            self.assertEqual(res[0]['severity'], 'error')
            self.assertIn(word, res[0]['message'])

    def test_p008_approval_must_be_a_real_checkpoint(self):
        root = self.project()
        (root / '2-pod/environments.yaml').write_text(ENV_OK, encoding='utf-8')
        for ref, bad in (('HC-001', False), ('HC-999', True)):
            (root / '2-pod/tools-and-permissions.yaml').write_text('tools:\n  - {name: post, effect: write, hl: HL2, approval: %s, environment: sandbox}\n' % ref, encoding='utf-8')
            self.assertEqual('P008' in self.codes(root, 'pod')[1], bad)

    def test_p008_runs_for_every_platform_and_checks_workflow_targets(self):
        root = self.init('agensia')
        (root / '2-pod/tools-and-permissions.yaml').write_text('tools:\n  - {name: pay, effect: irreversible, hl: HL4, approval: "not needed", environment: live}\n', encoding='utf-8')
        (root / '2-pod/environments.yaml').write_text(ENV_OK, encoding='utf-8')
        self.assertEqual(len(self.codes(root, 'pod')[1]['P008']), 3)
        wf = root / '2-pod/workflows/workflows.yaml'
        for env, status, bad in (('live', 'specified', True), ('ghost', 'verified', True), ('unverified', 'verified', True), ('unverified', 'specified', False), ('sandbox', 'verified', False)):
            with self.subTest(env=env, status=status):
                wf.write_text('schema: agensia-workflows/1\nworkflows:\n  - {id: WF-001, environment: %s, status: %s, tasks: []}\n' % (env, status), encoding='utf-8')
                hits = [f for f in self.codes(root, 'pod')[1].get('P008', []) if f['id'] == 'WF-001']
                self.assertEqual(bool(hits), bad)

    def test_pod_file_slips_are_errors(self):
        self.assertTrue(self.p008('tool:\n  - {name: pay, effect: irreversible, hl: HL4, environment: live}\n'))
        self.assertTrue(self.p008(TOOLS_OK, 'environment: []\n'))
        twice = ENV_OK + '  - {id: live, kind: non-production, verified: true, evidence: "x"}\n'
        self.assertTrue(any('more than once' in f['message'] for f in self.p008(TOOLS_OK, twice)))
        for old, new in (('kind: erp_action', 'kind: erp-action'), ('requirements: [HC-001], checkpoint: HC-001', 'requirements: []'),
                         ('requirements: [HC-001], checkpoint: HC-001', 'requirements: [HC-999], checkpoint: HC-999')):
            with self.subTest(new):
                root = self.project()
                edit(root / '2-pod/workflows/workflows.yaml', old, new)
                self.assertIn('P002', self.codes(root, 'pod')[1])
        root = self.project()
        wf = root / '2-pod/workflows/workflows.yaml'
        edit(wf, 'kind: human_request', 'kind: analysis')
        edit(wf, 'requirements: [AG-002, IR-001]', 'requirements: [AG-002, IR-001], irreversible: false, consequential: false')
        self.assertIn('P002', self.codes(root, 'pod')[1])  # the linked agent requirement says it is irreversible

    def test_unfilled_pod_templates_do_not_pass_strict(self):
        root = self.project()
        for name in ('agent-spec.md', 'instructions.md', 'tools-permissions.yaml'):
            shutil.copy(SKILLS / 'make-pod/assets' / ('template-' + name), root / '2-pod' / name.replace('tools-permissions', 'tools-and-permissions'))
        code, found = self.codes(root, 'pod', strict=True)
        self.assertEqual(code, 1)
        self.assertGreaterEqual(sum('placeholder' in f['message'] for f in found['P007']), 3)

    def test_registry_template_example_passes_its_own_check(self):
        text = (SKILLS / 'make-pod/assets/template-workflow-registry.yaml').read_text(encoding='utf-8')
        self.assertNotRegex(text, r'requirements: \[AC-')

    def test_p002_needs_both_statements_and_reads_write_contracts(self):
        root = self.init('generic')
        wf = root / '2-pod/workflows/workflows.yaml'
        for task, bad in (('kind: erp_action, irreversible: false', True), ('kind: erp_action, irreversible: false, consequential: false', False),
                          ('kind: analysis, write_contract: {operation: delete}', True), ('kind: analysis', False)):
            with self.subTest(task):
                wf.write_text('schema: agensia-workflows/1\nworkflows:\n  - id: WF-001\n    tasks:\n      - {id: WF-001-T1, %s}\n' % task, encoding='utf-8')
                self.assertEqual('P002' in self.codes(root, 'pod')[1], bad)

    def test_p008_bad_yaml_is_a_finding(self):
        res = self.p008('tools: [\n')
        self.assertIn('not valid YAML', res[0]['message'])


class YamlFallbackTests(unittest.TestCase):
    def test_vendored_yaml_used_when_pyyaml_missing(self):
        saved = {k: v for k, v in sys.modules.items() if k == 'yaml' or k.startswith('yaml.')}
        for k in saved:
            del sys.modules[k]

        class Block:  # hides an installed PyYAML until the vendored folder is on sys.path
            @staticmethod
            def find_spec(name, path=None, target=None):
                if name == 'yaml' and not any(p.endswith('_vendor') for p in sys.path):
                    raise ImportError('blocked for test')
        sys.meta_path.insert(0, Block)
        try:
            sp = importlib.util.spec_from_file_location('podkit_nopyyaml', PODKIT)
            mod = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(mod)
            self.assertEqual(Path(mod.yaml.__file__).resolve().parent.parent, (PODKIT.parent / '_vendor').resolve())
            self.assertEqual(mod.yaml.safe_load('a: [1, 2]\nb: {c: x}'), {'a': [1, 2], 'b': {'c': 'x'}})
        finally:
            sys.meta_path.remove(Block)
            for k in [k for k in sys.modules if k == 'yaml' or k.startswith('yaml.')]:
                del sys.modules[k]
            sys.modules.update(saved)
            sys.path[:] = [p for p in sys.path if not p.endswith('_vendor')]

    def test_vendored_copies_are_identical(self):
        for skill in ('research-pod', 'spec-pod', 'make-pod'):
            for f in (PODKIT.parent / '_vendor').rglob('*.py'):
                dst = SKILLS / skill / 'scripts/_vendor' / f.relative_to(PODKIT.parent / '_vendor')
                self.assertEqual(dst.read_bytes(), f.read_bytes())
            self.assertTrue((SKILLS / skill / 'scripts/_vendor/PyYAML-LICENSE').is_file())


class StrictGateTests(Base):
    """A strict check must not go quiet because of a typo, an empty template or a shape it did not expect."""

    def change(self, fn, root=None):
        import yaml
        root = root or self.project()
        d = yaml.safe_load(self.req(root).read_text(encoding='utf-8'))
        fn(d)
        self.req(root).write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True), encoding='utf-8', newline='\n')
        run('generate', root)
        return root

    def item(self, d, ident):
        return next(r for r in d['requirements'] if r['id'] == ident)

    def test_a_typo_never_switches_off_the_write_checkpoint(self):
        def bypass(d):
            for r in d['requirements']:
                if r['type'] == 'agent':
                    r['irreversible'] = r['consequential'] = False
            for p in d['process']:
                p['next'] = [str(n).replace('PS-004: match', 'PS-006: match') for n in p.get('next') or []]
        for value in ('write', 'Write', ' WRITE', 'wrte', None):
            with self.subTest(value=value):
                def fn(d):
                    bypass(d)
                    self.item(d, 'IR-001')['direction'] = value
                code, found = self.codes(self.change(fn), 'spec', strict=True)
                self.assertEqual(code, 1)
                self.assertIn('A002', found)

    def blocked(self, fn, rule='A002'):
        root = self.change(fn)
        code, found = self.codes(root, 'spec', strict=True)
        self.assertEqual(code, 1)
        self.assertIn(rule, found)
        self.assertEqual(run('baseline', root, '--version', '1.0.0')[0], 1)

    def test_only_an_active_human_checkpoint_counts(self):
        self.blocked(lambda d: self.item(d, 'HC-001').update(status='withdrawn'))
        self.blocked(lambda d: self.item(d, 'HC-001').update(approver='ROLE-002'), 'A004')
        root = self.change(lambda d: (self.item(d, 'HC-001').update(approver='ROLE-002'), d.update(waivers=[{'rule': 'A004', 'id': 'HC-001', 'reason': 'x', 'approved_by': 'ROLE-001', 'expires': (dt.date.today() + dt.timedelta(days=90)).isoformat()}])))
        self.assertEqual(self.codes(root, 'spec', strict=True)[0], 1)

    def test_a_loop_or_an_asis_step_does_not_hide_a_write(self):
        def loop(d):
            live = [p for p in d['process'] if not p.get('asis')]
            write = next(p for p in live if 'IR-001' in (p.get('requirements') or []))
            for p in live:
                if p.get('bpmn_type') == 'start_event':
                    p['bpmn_type'] = 'task'
                p['next'] = [str(n).replace('PS-004: match', '%s: match' % write['id']) for n in p.get('next') or []] or [live[0]['id']]
        self.blocked(loop)
        self.blocked(lambda d: [p.update(asis=True) for p in d['process'] if 'IR-001' in (p.get('requirements') or [])])

    def test_no_reply_and_rejection_never_approve(self):
        for text, bad in (('approve automatically and post', True), ('post anyway', True), ('auto-approve, no need to ask', True), ('no reply counts as approval', True),
                          ('proceed', True), ('hold and remind the owner', False), ('no reply is never approval; escalate', False), ('return to the clerk', False)):
            for field in ('on_timeout', 'on_reject'):
                with self.subTest(text=text, field=field):
                    root = self.change(lambda d: self.item(d, 'HC-001').update({field: text}))
                    self.assertEqual('A004' in self.codes(root, 'spec')[1], bad)

    def test_misspelt_safety_field_is_an_error(self):
        def fn(d):
            ag = next(r for r in d['requirements'] if r['type'] == 'agent')
            ag['irreversable'] = ag.pop('irreversible', True)
        found = self.codes(self.change(fn), 'spec')[1]
        self.assertTrue(any('did you mean "irreversible"' in f['message'] for f in found['S001']))

    def test_restricted_data_in_any_spelling(self):
        for value, bad in (('Restricted', True), ('top secret', True), ('restricted', True), ('internal', False), ('none', False)):
            with self.subTest(value=value):
                def fn(d):
                    self.item(d, 'DR-001')['pii_class'] = value
                    next(r for r in d['roles'] if r['id'] == 'ROLE-004')['access_level'] = 1
                    d['permissions'].append({'role': 'ROLE-004', 'object': 'DR-001', 'rights': 'CRUDAX', 'enforced_by': 'scope'})
                found = self.codes(self.change(fn), 'spec')[1]
                self.assertEqual(any(f['id'].startswith('PERM:ROLE-004') for f in found.get('A009', [])), bad)
                self.assertNotIn('A005', found)

    def test_rights_the_tool_recommends_are_accepted(self):
        for rights in ('R (limited, need-to-know, logged)', 'none', 'No access', 'n/a', '-'):
            with self.subTest(rights):
                found = self.codes(self.change(lambda d: d['permissions'].append({'role': 'ROLE-004', 'object': 'DR-001', 'rights': rights, 'enforced_by': 'scope'})), 'spec')[1]
                self.assertNotIn('S001', found)

    def test_wrong_shapes_and_missing_ids_are_named(self):
        root = self.change(lambda d: d.update(requirements={'FR-001': {}}, roles={}))
        self.assertIn('S001', self.codes(root, 'spec')[1])
        root = self.change(lambda d: d['stories'][0].pop('id'))
        found = self.codes(root, 'spec')[1]
        self.assertIn('Entry 1 of "stories"', found['S002'][0]['message'])
        code, out = run('generate', root)
        self.assertEqual(code, 2)
        self.assertIn('stories', out)
        root = self.project()
        edit(root / 'pod-project.yaml', 'gates:', 'gates: []\nold_gates:')
        self.assertEqual(run('status', root)[0], 2)

    def test_duplicate_key_is_an_error_with_a_line(self):
        root = self.project()
        path = self.req(root)
        path.write_text(path.read_text(encoding='utf-8') + '\nrisks: []\n', encoding='utf-8')
        code, out = run('check', root, '--scope', 'spec')
        self.assertEqual(code, 2)
        self.assertRegex(out, r'"risks" is written twice \(line \d+\)')

    def test_baseline_keeps_comments_and_nested_status(self):
        root = self.change(lambda d: d['pack'].update(access_matrix={'status': 'approved', 'source': 'SRC-DOC-001', 'approved_by': 'ROLE-001'}))
        import yaml
        man = root / 'pod-project.yaml'
        man.write_text(re.sub(r'^(\s+B1:).*$', r'\1 null            # requirements, e.g. v1.0.0', man.read_text(encoding='utf-8'), flags=re.M), encoding='utf-8')
        self.assertEqual(run('baseline', root, '--version', '1.0.0')[0], 0)
        self.assertEqual(yaml.safe_load(man.read_text(encoding='utf-8'))['baselines']['B1'], 'v1.0.0 (pending-signature)')
        self.assertEqual(yaml.safe_load(self.req(root).read_text(encoding='utf-8'))['pack']['access_matrix']['status'], 'approved')

    def test_line_ends_and_system_files_do_not_break_a_baseline(self):
        root = self.project()
        run('baseline', root, '--version', '1.0.0')
        snap = root / '1-requirements/_versions/v1.0.0'
        for path in snap.rglob('*.*'):
            if path.suffix in ('.md', '.yaml'):
                path.write_bytes(path.read_bytes().replace(b'\n', b'\r\n'))
        (snap / '.DS_Store').write_bytes(b'\0\1')
        self.assertEqual(run('diff', root, '--from', '1.0.0')[0], 0)

    def test_finalise_refuses_a_changed_document(self):
        root = self.project()
        run('baseline', root, '--version', '1.0.0')
        snap = root / '1-requirements/_versions/v1.0.0/prd.md'
        snap.write_text(snap.read_text(encoding='utf-8') + '\nThe price is doubled.\n', encoding='utf-8')
        edit(self.req(root), 'signoff: []', 'signoff:\n  - {role: ROLE-001, name: A. Owner, org: client, date: 2026-02-01, method: email, evidence: message id 123}')
        code, out = run('baseline', root, '--version', '1.0.0', '--finalise')
        self.assertEqual(code, 1)
        self.assertIn('prd.md', out)

    def test_diff_sees_scope_and_pack_changes(self):
        root = self.project()
        run('baseline', root, '--version', '1.0.0')

        def fn(d):
            d['scope']['out'] = d['scope']['out'][1:]
            d['scope']['in'] = ['Pay suppliers']
            d['pack']['main_outcome'] = 'OUT-09'
        code, out = run('diff', self.change(fn, root), '--from', '1.0.0')
        self.assertEqual(code, 0)
        for text in ('OOS-001', 'SCOPE', 'PACK', 'MAJOR'):
            self.assertIn(text, out)

    def test_windows_code_page_output(self):
        root = self.tmp / 'ag'
        run('init', root, '--key', 'demo', '--title', 'Demo', '--client', 'Example', '--platform', 'agensia')
        code = ('import sys,io,runpy;sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding="cp1252");sys.argv=["podkit","status",%r];runpy.run_path(%r,run_name="__main__")' % (str(root), str(PODKIT)))
        res = subprocess.run([sys.executable, '-c', code], capture_output=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('\u2192', res.stdout.decode('utf-8'))

    def test_research_heading_that_would_be_ignored(self):
        root = self.project()
        path = next((root / '0-research').rglob('claims.md'))
        for head in ('## CLM-090 - Clerks bypass approval', '### CLM-091: Deep'):
            with self.subTest(head):
                keep = path.read_text(encoding='utf-8')
                path.write_text(keep + '\n' + head + '\n', encoding='utf-8')
                self.assertTrue(any('is not read' in f['message'] for f in self.codes(root, 'research')[1]['R001']))
                path.write_text(keep, encoding='utf-8')

    def test_role_names_and_may_are_not_weak_words(self):
        def fn(d):
            for r in d['roles']:
                if r['id'] == 'ROLE-002':
                    old, r['name'] = r['name'], 'Customer Support Agent'
            for q in d['requirements']:
                q['statement'] = q['statement'].replace(old, 'Customer Support Agent')
        self.assertNotIn('Q004', self.codes(self.change(fn), 'spec')[1])


class DraftTests(Base):
    def test_blocking_question_stops_strict_and_baseline(self):
        root = self.project()
        row = 'open_questions:\n  - {id: OQ-090, question: Who covers, owner: ROLE-001, due: 2026-03-01, blocking: true, status: %s}'
        req = self.req(root).read_text(encoding='utf-8')
        self.assertRegex(req, r'(?m)^open_questions:')
        head = re.sub(r'(?ms)^open_questions:.*?(?=^\S)', '', req)
        for status, sev in (('open', 'warning'), ('answered', None)):
            self.req(root).write_text(head + '\n' + row % status + '\n', encoding='utf-8')
            run('generate', root)
            self.assertEqual([f['severity'] for f in self.codes(root, 'spec')[1].get('S009', [])], [sev] if sev else [])
            self.assertEqual(run('baseline', root, '--version', '1.0.0')[0], 1 if sev else 0)

    def test_only_shows_one_group_and_counts_the_rest(self):
        root = self.project()
        (root / '1-requirements/fds.md').unlink()
        self.assertEqual(run('check', root, '--scope', 'spec')[0], 1)
        code, out = run('check', root, '--scope', 'spec', '--only', 'PT')
        self.assertEqual(code, 0)
        self.assertRegex(out, r'only PT rules are shown; [1-9]\d* other finding')
        self.assertNotIn('a clean check is not approval', out)

        for wrong in ('ZZ', 'PT9', ''):
            self.assertEqual(run('check', root, '--scope', 'spec', '--only', wrong or ',')[0], 2)
        self.assertEqual(run('check', root, '--scope', 'spec', '--only', 'S005,A002')[0], 1)

    def test_at_most_with_a_number_is_a_limit(self):
        root = self.project()
        old = re.search(r'statement: "(When an invoice[^"]*)\."', self.req(root).read_text(encoding='utf-8')).group(1)
        edit(self.req(root), old, old + ' in at most 30 seconds')
        self.assertFalse([f for f in self.codes(root, 'spec')[1].get('Q004', []) if 'most' in f['message']])


class FileSafetyTests(Base):
    def linked(self, inside, outside, folder=False):
        shutil.rmtree(inside) if inside.is_dir() else inside.unlink(missing_ok=True)
        try:
            inside.symlink_to(outside, target_is_directory=folder)
        except (OSError, NotImplementedError):
            self.skipTest('links are not available')

    def test_links_out_of_the_project_are_refused(self):
        root = self.project()
        secret = self.tmp / 'secret.txt'
        secret.write_text('# private\n', encoding='utf-8')
        run('check', root, '--scope', 'spec')
        (root / 'README.md').write_text('# Demo\n', encoding='utf-8')
        for inside, argv in (('1-requirements/prd.md', ('handover',)), ('1-requirements/_build/check-spec.json', ('check', '--scope', 'spec')), ('README.md', ('status', '--write'))):
            with self.subTest(inside):
                keep = (root / inside).read_bytes()
                self.linked(root / inside, secret)
                self.assertEqual(run(argv[0], root, *argv[1:])[0], 2)
                self.assertEqual(secret.read_text(encoding='utf-8'), '# private\n')
                (root / inside).unlink()
                (root / inside).write_bytes(keep)
        self.assertFalse((root / 'handover/handover.html').exists())

    def test_yaml_alias_expansion_is_an_error_not_a_crash(self):
        root = self.project()
        bomb = 'a0: &a0 [x, x]\n' + ''.join('a%d: &a%d [%s]\n' % (n, n, ', '.join(['*a%d' % (n - 1)] * 9)) for n in range(1, 9))
        for text in (bomb, 'a: &a [*a]\n'):
            (root / 'pod-project.yaml').write_text(text, encoding='utf-8')
            self.assertEqual(run('status', root)[0], 2)

    def test_bom_and_wrong_encoding(self):
        root = self.project()
        path = self.req(root)
        path.write_bytes(b'\xef\xbb\xbf' + path.read_bytes())
        self.assertEqual(run('check', root, '--scope', 'spec')[0], 0)
        path.write_bytes('pack: {title: caf\u00e9}'.encode('latin-1'))
        self.assertEqual(run('check', root, '--scope', 'spec')[0], 2)

    def test_handover_out_never_replaces_project_files(self):
        root = self.project()
        for name in ('1-requirements/requirements.yaml', 'pod-project.yaml', '1-requirements/prd.md'):
            keep = (root / name).read_bytes()
            self.assertEqual(run('handover', root, '--out', name)[0], 2)
            self.assertEqual((root / name).read_bytes(), keep)
        mine = root / 'mine.html'
        mine.write_text('my page', encoding='utf-8')
        self.assertEqual(run('handover', root, '--out', 'mine.html')[0], 1)
        self.assertEqual(run('handover', root)[0], 0)
        self.assertEqual(run('handover', root)[0], 0)  # its own page may be rebuilt

    def test_handover_page_policy(self):
        root = self.project()
        pages = []
        for _ in range(2):
            run('handover', root)
            pages.append((root / 'handover/handover.html').read_text(encoding='utf-8'))
        page = pages[0]
        nonce = re.search(r"script-src 'nonce-([^']+)'", page).group(1)
        self.assertGreaterEqual(len(nonce), 20)
        self.assertNotIn(nonce, pages[1])
        self.assertIn("default-src 'none'", page)
        for tag in re.findall(r'<script\b[^>]*>', page):
            with self.subTest(tag[:90]):
                self.assertTrue('nonce="%s"' % nonce in tag or 'application/json' in tag or re.search(r'@\d+\.\d+\.\d+/.*integrity="sha384-', tag))


class HandoverTests(Base):
    TEMPLATE = '<html><title>{{TITLE}}</title><nav>{{NAV}}</nav><p>{{SUBTITLE}}</p><div>{{HERO}}</div><i>{{GENERATED}}</i><script type="application/json" id="d">{{DOCS_JSON}}</script></html>'

    def skill_layout(self, with_template=True):
        skill = self.tmp / 'skill'
        (skill / 'scripts').mkdir(parents=True)
        shutil.copy(PODKIT, skill / 'scripts/podkit.py')
        shutil.copytree(PODKIT.parent / '_vendor', skill / 'scripts/_vendor',
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        if with_template:
            (skill / 'assets').mkdir()
            (skill / 'assets/handover-template.html').write_text(self.TEMPLATE, encoding='utf-8')
        return skill / 'scripts/podkit.py'

    def test_handover_builds_html_via_vendored_layout(self):
        root = self.project()
        (root / '1-requirements/diagrams').mkdir()
        (root / '1-requirements/diagrams/ctx.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding='utf-8')
        (root / '1-requirements/diagrams/flow.html').write_text('<html><body>"flow"</body></html>', encoding='utf-8')
        edit(root / '1-requirements/prd.md', '*Figure 1 - Pod overview.*', '![Context](diagrams/ctx.svg)\n\n![Flow](diagrams/flow.html)\n\nEnd </script> text\n\n*Figure 1 - Pod overview.*')
        script = self.skill_layout()
        proc = subprocess.run([sys.executable, '-I', str(script), 'handover', str(root), '--title', 'My <pack>'], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        html_text = (root / 'handover/handover.html').read_text(encoding='utf-8')
        self.assertIn('Invoice Pod PRD', html_text)
        self.assertIn('Invoice Pod functional design', html_text)
        self.assertIn('My &lt;pack&gt;', html_text)
        for ph in ('TITLE', 'SUBTITLE', 'NAV', 'HERO', 'DOCS_JSON', 'GENERATED'):
            self.assertNotIn('{{%s}}' % ph, html_text)
        self.assertEqual(html_text.count('</script>'), 1)  # embedded text cannot close the script
        self.assertIn('data:image/svg+xml;base64,', html_text)
        self.assertIn('srcdoc=', html_text)
        data = json.loads(re.search(r'id="d">(.*)</script>', html_text, re.S).group(1))
        self.assertEqual([d['id'] for d in data][:2], ['prd', 'user-matrix'])
        self.assertIn('</script>', data[0]['markdown'])

    def test_handover_without_template_exits_2(self):
        root = self.project()
        script = self.skill_layout(with_template=False)
        proc = subprocess.run([sys.executable, '-I', str(script), 'handover', str(root)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        self.assertIn('template not found', proc.stderr)

    def test_handover_with_real_shared_template(self):
        template = REPO / 'shared/podkit/assets/handover-template.html'
        if not template.is_file():
            self.skipTest('shared template not written yet')
        root = self.project()
        code, out = run('handover', root, '--include', 'prd,fds,user-matrix')
        self.assertEqual(code, 0, out)
        text = (root / 'handover/handover.html').read_text(encoding='utf-8')
        for ph in ('TITLE', 'SUBTITLE', 'NAV', 'HERO', 'DOCS_JSON', 'GENERATED'):
            self.assertNotIn('{{%s}}' % ph, text)
        for title in ('Invoice Pod PRD', 'Invoice Pod functional design', 'User and role matrix'):
            self.assertIn(title, text)
        self.assertIn('class="nav-link" href="#doc-prd"', text)
        self.assertIn('<dl class="facts">', text)
        self.assertIn('chip gate approved', text)
        self.assertIn('Invoice exceptions demo', text)
        self.assertEqual(text.count('</script>'), template.read_text(encoding='utf-8').count('</script>'))

    def test_hostile_gate_value_cannot_inject_markup(self):
        root = self.project()
        edit(root / 'pod-project.yaml', 'D2: open', "D2: 'x\"><svg/onload=alert(1)>'")
        script = self.skill_layout()
        proc = subprocess.run([sys.executable, '-I', str(script), 'handover', str(root)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        text = (root / 'handover/handover.html').read_text(encoding='utf-8')
        self.assertNotIn('<svg', text)
        self.assertIn('chip gate unknown', text)
        self.assertNotIn('sandbox="allow-scripts"', text)

    def test_unknown_volume_is_exit_2(self):
        root = self.project()
        self.assertEqual(run('handover', root, '--include', 'nope')[0], 2)


class CliTests(Base):
    def test_runs_isolated(self):
        proc = subprocess.run([sys.executable, '-I', str(PODKIT), '--help'], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn('handover', proc.stdout)

    def test_not_a_project_is_exit_2(self):
        self.assertEqual(run('status', self.tmp)[0], 2)


if __name__ == '__main__':
    unittest.main()
