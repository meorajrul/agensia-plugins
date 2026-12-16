import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

spec=importlib.util.spec_from_file_location('skill_bundle',Path(__file__).parents[1]/'skill_bundle.py')
bundle=importlib.util.module_from_spec(spec);spec.loader.exec_module(bundle)

class BundleTests(unittest.TestCase):
    def fixture(self,root):
        skill=root/'plugins/example/skills/example';skill.mkdir(parents=True)
        (skill/'SKILL.md').write_text('---\nname: example\ndescription: Test export behavior.\nmetadata:\n  task: Review a request\n  result: A review\n---\n\nUse references/details.md.\n', encoding='utf-8')
        (skill/'references').mkdir();(skill/'references/details.md').write_text('Required details', encoding='utf-8')
        (root/'docs').mkdir()
        (root/'README.md').write_text('# Example\n', encoding='utf-8');(root/'plugins/example/README.md').write_text('# Example\n', encoding='utf-8')
        (root/'plugins/example/.claude-plugin').mkdir();(root/'plugins/example/.claude-plugin/plugin.json').write_text('{"name":"example"}', encoding='utf-8')
        (root/'plugins/example/plugin.json').write_text(json.dumps({'$schema':'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json','name':'example'}), encoding='utf-8')
        return skill

    def test_export_preserves_resources_and_excludes_private_files(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
            root=Path(tmp).resolve();skill=self.fixture(root)
            (skill/'.secret').mkdir();(skill/'.secret/never-read.txt').write_text('private fixture', encoding='utf-8')
            (skill/'.env').write_text('fixture', encoding='utf-8');(skill/'config.local.json').write_text('{}', encoding='utf-8')
            try:
                (skill/'outside-link').symlink_to(root/'README.md')
            except OSError:
                pass  # Optional filesystem capability; dedicated tests cover link rejection.
            with patch.object(bundle,'ROOT',root):
                bundle.export('example',None,os.path.relpath(root/'out'))
                with zipfile.ZipFile(root/'out/example.zip') as z:
                    self.assertEqual(set(z.namelist()),{'example/SKILL.md','example/references/details.md'})
                    self.assertEqual(z.read('example/references/details.md'),b'Required details')
                with self.assertRaisesRegex(ValueError,'overwrite'):bundle.export('example',None,os.path.relpath(root/'out'))

    def test_history_stays_out_of_catalog_and_exports(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
            root = Path(tmp).resolve()
            skill = self.fixture(root)
            with patch.object(bundle, 'ROOT', root):
                before = bundle.digest(skill)
                for name in ('AUDIT-2026-01-01.md', 'agent-logs/log.txt', 'platform-history/notes.md',
                             'audit-log.json', 'work.session.jsonl', 'CHANGELOG.md'):
                    target = skill/name
                    target.parent.mkdir(exist_ok=True)
                    target.write_text('local history')
                self.assertEqual(before, bundle.digest(skill))
                bundle.render()
                self.assertIn('Review a request', (root/'README.md').read_text(encoding='utf-8'))
                out = os.path.relpath(root/'out')
                bundle.export_plugin('example', out)
                with zipfile.ZipFile(root/'out/example-plugin.zip') as z:
                    self.assertIn(b'../skills/example/SKILL.md', z.read('example/docs/skill-catalog.md'))
                    self.assertFalse(any(b'local history' in z.read(name) for name in z.namelist()))

    def test_unicode_fingerprint_survives_windows_newlines(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();skill=self.fixture(root)
            resource=skill/'references/details.md'
            resource.write_bytes('Résumé — 中文\n'.encode('utf-8'))
            before=bundle.digest(skill)
            resource.write_bytes('Résumé — 中文\r\n'.encode('utf-8'))
            self.assertEqual(before,bundle.digest(skill))
            resource.write_bytes('Changed résumé\r\n'.encode('utf-8'))
            self.assertNotEqual(before,bundle.digest(skill))

    def test_ambiguous_yaml_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();skill=self.fixture(root)
            p=skill/'SKILL.md'
            p.write_text(p.read_text(encoding='utf-8').replace('name: example', 'name: example\nname: second'),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'duplicate YAML field'):bundle.front(p)

    def test_export_rejects_protected_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();self.fixture(root)
            with patch.object(bundle,'ROOT',root):
                with self.assertRaisesRegex(ValueError,'Protected output'):bundle.export('example',None,'.secret/output')

    def test_resource_edit_invalidates_both_readmes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();skill=self.fixture(root)
            with patch.object(bundle,'ROOT',root):
                bundle.render();bundle.validate()
                before=(root/'README.md').read_text(encoding='utf-8');plugin_before=(root/'plugins/example/README.md').read_text(encoding='utf-8')
                (skill/'references/details.md').write_text('Changed behavior', encoding='utf-8')
                with self.assertRaisesRegex(ValueError,'Documentation out of date'):bundle.render(check=True)
                bundle.render();bundle.validate()
                self.assertNotEqual(before,(root/'README.md').read_text(encoding='utf-8'))
                self.assertNotEqual(plugin_before,(root/'plugins/example/README.md').read_text(encoding='utf-8'))

    def test_invalid_name_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();skill=self.fixture(root)
            p=skill/'SKILL.md';p.write_text(p.read_text(encoding='utf-8').replace('name: example','name: Bad Name'), encoding='utf-8')
            with patch.object(bundle,'ROOT',root):
                with self.assertRaisesRegex(ValueError,'invalid name'):bundle.validate()

    def test_host_path_in_reference_blocks_bundle_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();skill=self.fixture(root)
            p=skill/'references/details.md';p.write_text('Read `/Users/example/process.md`.\n', encoding='utf-8')
            with patch.object(bundle,'ROOT',root):
                bundle.render()
                with self.assertRaisesRegex(ValueError,'Workspace routing errors'):bundle.validate()

    def test_nested_protected_entrypoints_are_never_validated_or_catalogued(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();skill=self.fixture(root)
            protected=skill/'.secret';protected.mkdir()
            (protected/'SKILL.md').write_text('Invalid fixture that must be excluded', encoding='utf-8')
            top_protected=root/'plugins/.secret';top_protected.mkdir()
            (top_protected/'SKILL.md').write_text('Invalid top-level fixture that must be excluded', encoding='utf-8')
            with patch.object(bundle,'ROOT',root):
                bundle.render();bundle.validate()
                self.assertEqual(len(bundle.skills()),1)

    def test_claude_plugin_export_keeps_claude_manifest_and_portable_does_not(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
            root=Path(tmp).resolve();skill=self.fixture(root)
            (skill/'agents').mkdir();(skill/'agents/openai.yaml').write_text('policy:\n  allow_implicit_invocation: true\n',encoding='utf-8')
            out=os.path.relpath(root/'out')
            with patch.object(bundle,'ROOT',root):
                bundle.export_plugin('example',out)
                bundle.export_plugin('example',out,'claude')
                with zipfile.ZipFile(root/'out/example-plugin.zip') as z:
                    names=set(z.namelist())
                    self.assertNotIn('example/.claude-plugin/plugin.json',names)
                    self.assertIn('example/skills/example/agents/openai.yaml',names)
                with zipfile.ZipFile(root/'out/example-claude-plugin.zip') as z:
                    names=set(z.namelist())
                    self.assertIn('example/.claude-plugin/plugin.json',names)
                    self.assertIn('example/plugin.json',names)
                    self.assertIn('example/skills/example/SKILL.md',names)
                with self.assertRaisesRegex(ValueError,'Unsupported'):bundle.export_plugin('example',out,'bogus')

    def test_manifest_versions_and_names_must_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve();self.fixture(root)
            plugin=root/'plugins/example'
            schema='https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'
            (plugin/'plugin.json').write_text(json.dumps({'$schema':schema,'name':'example','version':'1.0.0'}),encoding='utf-8')
            (plugin/'.claude-plugin/plugin.json').write_text(json.dumps({'name':'example','version':'1.0.0'}),encoding='utf-8')
            (plugin/'gemini-extension.json').write_text(json.dumps({'name':'example','version':'1.0.0','description':'x'}),encoding='utf-8')
            with patch.object(bundle,'ROOT',root):
                bundle.validate_plugin_manifest(plugin)
                (plugin/'gemini-extension.json').write_text(json.dumps({'name':'example','version':'1.0.1'}),encoding='utf-8')
                with self.assertRaisesRegex(ValueError,'gemini-extension.json version'):bundle.validate_plugin_manifest(plugin)
                (plugin/'gemini-extension.json').write_text(json.dumps({'name':'other','version':'1.0.0'}),encoding='utf-8')
                with self.assertRaisesRegex(ValueError,'gemini-extension.json name'):bundle.validate_plugin_manifest(plugin)

if __name__=='__main__':unittest.main()
