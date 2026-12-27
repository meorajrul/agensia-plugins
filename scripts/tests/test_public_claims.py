"""Public text that contains numbers or promises is checked here, so an example cannot contradict itself."""
import importlib.util
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest
import zipfile

REPO = Path(__file__).resolve().parents[2]
SKILLS = REPO / 'plugins/agensia-harness/skills'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def text(path):
    return (REPO / path).read_text(encoding='utf-8')


class ExampleTests(unittest.TestCase):
    def test_invoice_run_log_adds_up(self):
        doc = (SKILLS / 'make-pod/references/example-invoice-approval.md').read_text(encoding='utf-8')
        base, seen = None, 0
        for run, pct, good, total, b, c, gate in re.findall(r'^\| (R\d) \|.*?\| ([\d.]+)% \((\d+)/(\d+)\) \| (\S+) \| (\S+) \| .*? \| (.*?) \|$', doc, re.M):
            good, total, seen = int(good), int(total), seen + 1
            self.assertAlmostEqual(good / total * 100, float(pct), delta=0.06, msg=run)
            if base is not None:
                self.assertLessEqual(int(b), total - base, run)  # you cannot fix more cases than were failing
                self.assertEqual(good, base + int(b) - int(c), run)
            if base is None or gate == 'PROMOTE':
                base = good
        self.assertEqual(seen, 4)

    def test_supplier_scores_and_order(self):
        doc = (SKILLS / 'spec-pod/references/pod-type-decision.md').read_text(encoding='utf-8')
        val = {k: float(re.sub(r'[^\d.]', '', v)) for k, v in re.findall(r'^\| (P-\d\d) \| [^|]+ \| (?:Requirement|Preference) \| ([^|]+) \|', doc, re.M)}
        self.assertEqual(val['P-04'] + val['P-05'] + val['P-06'], 100)

        def part(x, worst, best):
            return max(0, min(100, 100 * (x - worst) / (best - worst)))

        def score(price, days, months):
            return (part(price, val['P-01'], val['P-08']) * val['P-04'] + part(days, val['P-02'], val['P-09']) * val['P-05']
                    + part(months, val['P-03'], val['P-10']) * val['P-06']) / 100
        a, b, d = score(46000, 10, 12), score(42000, 13, 24), score(41999, 14, 12)
        for name, value in (('A', a), ('B', b), ('D', d)):
            self.assertRegex(doc, r'\b%s scores %.1f' % (name, value))
        self.assertGreater(b - a, val['P-11'])
        self.assertGreater(b, d)

    def test_quotation_example_is_the_same_in_every_guide(self):
        docs = {k: (SKILLS / ('spec-pod/references/pod-type-%s.md' % k)).read_text(encoding='utf-8') for k in ('decision', 'setup', 'uat')}
        for fact in (r'RM46,000\W+10 days\W+12 months', r'RM42,000\W+13 days\W+24 months', r'RM39,000\W+21 days\W+24 months'):
            for name, doc in docs.items():
                self.assertRegex(doc, fact, name)

    def test_one_capability_limit_and_one_repeat_rule(self):
        for path in SKILLS.rglob('*.md'):
            doc = path.read_text(encoding='utf-8')
            self.assertNotRegex(doc, r'(?i)nine capabilities', path)
            self.assertNotRegex(doc, r'(?i)majority verdict', path)


class MakePodLayoutTests(unittest.TestCase):
    HOME = SKILLS / 'make-pod'

    def test_entrypoint_stays_short_and_complete(self):
        text = (self.HOME / 'SKILL.md').read_text(encoding='utf-8')
        self.assertLess(len(text), 22000)  # about 5,000 tokens: what Claude Code keeps of a skill after a long chat is compacted
        for must in ('## Strict production prohibition', '## Operating rules', '## Approval gates', '## Harness levels', '## Choose the path first', 'never above HL2', 'is **not** approval'):
            self.assertIn(must, text)
        for n in range(9):
            self.assertRegex(text, r'\| G%d \|' % n)
        self.assertEqual(len(re.findall(r'^\d+\. ', text.split('## Operating rules', 1)[1].split('\n## ', 1)[0], re.M)), 14)

    def test_each_stage_has_one_file_with_its_gate(self):
        text = (self.HOME / 'SKILL.md').read_text(encoding='utf-8')
        for n in range(9):
            files = list((self.HOME / 'references').glob('stage-%d-*.md' % n))
            self.assertEqual(len(files), 1)
            self.assertIn('](references/%s)' % files[0].name, text)
            self.assertIn('→ Gate G%d — ' % n, files[0].read_text(encoding='utf-8'))


class PublicRepoTests(unittest.TestCase):
    def test_marketplace_source_works_in_every_host(self):
        market = json.loads(text('.claude-plugin/marketplace.json'))
        self.assertNotIn('pluginRoot', market.get('metadata') or {})  # Copilot joins it with source; Claude ignores it
        for plugin in market['plugins']:
            self.assertTrue((REPO / plugin['source'] / '.claude-plugin/plugin.json').is_file())

    def test_borrowed_ideas_are_credited_where_they_are_used(self):
        credits = text('plugins/agensia-harness/ATTRIBUTION.md')
        life = text('shared/podkit/references/harness-lifecycle.md')
        for name in ('Agent Harness Engineering: A Survey', 'Birgitta Böckeler'):
            self.assertIn(name, credits)
            self.assertIn(name, life)

    def test_no_absolute_promise_about_production(self):
        for path in ('README.md', 'plugins/agensia-harness/README.md', 'docs/INSTALL.md'):
            self.assertIn('not a technical', text(path), path)
            self.assertNotRegex(text(path), r'(?i)they never change a live system', path)

    def test_single_skill_download_has_the_licence(self):
        bundle = load('bundle_claims', REPO / 'scripts/skill_bundle.py')
        out = REPO / 'dist' / 'test-licence'
        self.addCleanup(shutil.rmtree, out, True)
        bundle.export('agensia-harness', 'spec-pod', 'dist/test-licence')
        with zipfile.ZipFile(out / 'spec-pod.zip') as z:
            self.assertEqual(z.read('spec-pod/LICENSE'), (REPO / 'LICENSE').read_bytes())

    def test_hermes_works_from_a_linked_home_but_not_with_links_inside(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp).resolve()
            real = tmp / 'real/repo'
            skill = real / 'plugins/demo/skills/demo-skill'
            skill.mkdir(parents=True)
            (skill / 'SKILL.md').write_text('x', encoding='utf-8')
            shutil.copy(REPO / '__init__.py', real / '__init__.py')
            try:
                (tmp / 'home').symlink_to(tmp / 'real', target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest('links are not available')
            mod = load('hermes_linked', tmp / 'home/repo/__init__.py')
            names = []
            mod.register(type('Ctx', (), {'register_skill': lambda self, name, path: names.append(name)})())
            self.assertEqual(names, ['demo-skill'])
            (real / 'plugins/demo/skills/linked').symlink_to(skill, target_is_directory=True)
            self.assertEqual([n for n, _ in mod._skill_paths(real)], ['demo-skill'])


if __name__ == '__main__':
    unittest.main()
