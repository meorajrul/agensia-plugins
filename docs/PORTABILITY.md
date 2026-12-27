# Use Agensia Harness with your own files

Keep the complete selected skill folder, including references, assets and evaluations. Supply your own approved process sources, accountable owner and output destination. No business folder layout or environment URL is required. Missing evidence remains explicit.

## Import choices

| Host capability | Package |
|---|---|
| Claude plugin marketplace | Register this collection and select `agensia-harness` |
| Claude plugin upload (claude.ai, Claude Desktop) | Upload `agensia-harness-claude-plugin.zip` (keeps `.claude-plugin/plugin.json`) |
| Codex, Copilot, Cursor (Agent Plugins v1) | Register the collection marketplace, or import the portable plugin export |
| Gemini CLI | `gemini skills install … --path plugins/agensia-harness/skills`, or a local-path extension (`gemini-extension.json`) |
| Agent Skills or project skill discovery | Import each chosen folder under `plugins/agensia-harness/skills/` |
| Agent Plugins v1 | Import the complete child plugin export |
| Hermes native registration | `hermes plugins install meorajrul/agensia-plugins --enable`; see the install guide |
| Plain chat | Supply the skill and relevant bundled references as context |

Each skill also bundles `scripts/podkit.py` (Python 3.10+; PyYAML is bundled as a fallback in `scripts/_vendor`), a shared reference and a handover template, copied from `shared/podkit/` by `scripts/sync_podkit.py`. Run it from your workspace as `python3 -I <skill-dir>/scripts/podkit.py <command> <project-root>`. Without a shell, do the step by hand and record that the check was not run.

| podkit command | Does |
|---|---|
| `init` | Create the standard project folder (never overwrites) |
| `status` | Phase, gates, counts, next step |
| `index` | Build the research index from the research registers |
| `check` | Validate research, requirements or Pod files with stable rule codes |
| `generate` | Rebuild generated tables and diagrams from `requirements.yaml` |
| `starter` | Create the missing files of each Pod type with fixed headings (never overwrites) |
| `baseline` | Freeze requirements with a SHA-256 receipt |
| `diff` | ID-level diff against a baseline |
| `handover` | Render a single-file HTML handover |

Plugin identity is `agensia-harness`; skill identities are `research-pod`, `spec-pod` and `make-pod`. A host that qualifies skill names may display `agensia-harness:make-pod`. Importing instructions does not install integrations, authenticate accounts or grant authority.

## Local checks and exports

From the source collection root, use Python 3.10+ with the bundled YAML reader or the dependency in `scripts/requirements.txt`:

```sh
python3 scripts/thinking_frameworks.py --check
python3 scripts/sync_podkit.py --check
python3 scripts/skill_bundle.py docs --check
python3 scripts/skill_bundle.py validate
python3 scripts/skill_bundle.py export --plugin agensia-harness --skill make-pod --output ./dist/skills
python3 scripts/skill_bundle.py export --plugin agensia-harness --skill research-pod --output ./dist/skills
python3 scripts/skill_bundle.py export --plugin agensia-harness --skill spec-pod --output ./dist/skills
python3 scripts/skill_bundle.py export-plugin --plugin agensia-harness --output ./dist/plugins
python3 scripts/skill_bundle.py export-plugin --plugin agensia-harness --format claude --output ./dist/plugins
```

Keep the collection path short for Windows portability. The validator accepts `--target-root C:/AI/agensia-plugins` to measure a hypothetical destination without accessing it. Static validation is not live-host or runtime certification.

## Production boundary

Never create or push changes to production, on the target platform (Agensia or any other) or in any downstream system. This includes edits, uploads, submissions, publication, deployment, deletion, runs, schedules and production-connected writes. Verify non-production status for the platform and downstream resources before operations. Unknown or mixed targets stop dependent work. No approval or delegation waives this skill policy.

The portable plugin export omits native host adapters, including `.claude-plugin/`; `--format claude` keeps it for Claude plugin upload only. Each skill's `agents/openai.yaml` (Codex and ChatGPT display settings) stays in both exports. `plugin.json`, `.claude-plugin/plugin.json` and `gemini-extension.json` must share name and version; the validator checks this. Source installation and portable import are distinct routes. Neither publishes changes or starts a platform workflow.

See [installation instructions](INSTALL.md) for source setup, ZIP creation and platform-specific steps.
