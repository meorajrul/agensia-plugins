# Install Agensia Harness

Use all three skills together or install just the one you need. Choose the app you use below. You can decide later where the assistant will run.

**Quick start with a folder.** Download and extract the [source](https://github.com/meorajrul/agensia-plugins/archive/refs/heads/main.zip). Under `plugins/agensia-harness/skills/`, copy the complete folder for `research-pod`, `spec-pod` or `make-pod` into your app’s skills directory. Keep the files inside it together. If your app requires an upload, follow [ZIP setup](#downloads).

## Overview

| Host | Recommended method | Alternative |
|---|---|---|
| Claude Code | Plugin marketplace | Copy skills to `.claude/skills/` |
| claude.ai / Claude Desktop | Add marketplace | Upload skill ZIPs or the Claude plugin ZIP |
| OpenAI Codex | `codex plugin marketplace add` | Copy skills to `.agents/skills/` |
| ChatGPT | Upload skill ZIPs | Plugins Directory in the desktop app |
| Gemini CLI | `gemini skills install` | Local-path extension install |
| GitHub Copilot CLI / VS Code | Plugin marketplace | Copy skills to `.agents/skills/` |
| Cursor, Windsurf, Amp, OpenCode, Goose, Antigravity | Copy skills to `.agents/skills/` | Host-specific plugin import (check your host's current docs) |
| Hermes | `hermes plugins install` | Copy the skill folders |
| Kiro | Copy skills to `.kiro/skills/` | Import a skill folder from GitHub |

Install each skill in only one location per host. Hosts that read both `.claude/skills/` and `.agents/skills/` list duplicates if the skill is in both; remove older copies before reinstalling.

Host commands and paths change. Where this page says "check your host's current docs", the route was not confirmed end to end.

## Downloads

If a [GitHub release](https://github.com/meorajrul/agensia-plugins/releases) lists the version you want, download its packages. If the page is empty, build them: from the source folder with Python 3.10 or later, run the command for your app. On Windows use `py -3` in place of `python3`.

```sh
# Three individual skills
python3 scripts/skill_bundle.py export --plugin agensia-harness --output dist/skills
# Portable plugin
python3 scripts/skill_bundle.py export-plugin --plugin agensia-harness --output dist/plugins
# Native Claude plugin
python3 scripts/skill_bundle.py export-plugin --plugin agensia-harness --format claude --output dist/plugins
```

Choose the corresponding file from `dist/skills` or `dist/plugins`.

| ZIP | Use for |
|---|---|
| `research-pod.zip`, `spec-pod.zip`, `make-pod.zip` | One skill each: skill upload in Claude or ChatGPT, or a manual skill folder |
| `agensia-harness-claude-plugin.zip` | The whole plugin for Claude's Upload plugin (keeps `.claude-plugin/plugin.json`) |
| `agensia-harness-plugin.zip` | The whole plugin as a portable Agent Plugins v1 package, for hosts that import one (not for skill upload) |

Keep ZIPs zipped when uploading. Each skill ZIP has the skill folder at its top level.

## Python and PyYAML

Each skill bundles `scripts/podkit.py`, the project toolkit. It needs Python 3.10+. PyYAML is bundled as a fallback inside each skill's `scripts/_vendor`, so `pip install pyyaml` is not required. Where a host cannot run scripts, the skills still work by hand and record that checks were not run.

## Claude Code

```sh
claude plugin marketplace add meorajrul/agensia-plugins
claude plugin install agensia-harness@agensia-plugins
```

Inside a session use `/plugin marketplace add meorajrul/agensia-plugins` and `/plugin install agensia-harness@agensia-plugins`. The skills appear as `/agensia-harness:research-pod`, `/agensia-harness:spec-pod` and `/agensia-harness:make-pod`.

The plugin version pins the installed copy. Update from the `/plugin` panel or with `claude plugin update`, then `/reload-plugins`. Claude Code does not read `.agents/skills/`; for a manual install use `<project>/.claude/skills/<skill>/` or `~/.claude/skills/<skill>/`.

## claude.ai and Claude Desktop

Choose one route.

1. **Add marketplace** (updates with the repository): Customize → Plugins → Add → Add marketplace, then enter `meorajrul/agensia-plugins` and install `agensia-harness`.
2. **Skill ZIPs**: enable code execution and file creation if required (your organisation may control this). Open Customize → Skills → + → Create skill → Upload a skill, upload each skill ZIP and enable it. To update, upload the new ZIP again.
3. **Plugin ZIP**: Customize → Plugins → Add → Upload plugin, and upload `agensia-harness-claude-plugin.zip`. Do not upload the portable `agensia-harness-plugin.zip` here; it has no `.claude-plugin/plugin.json`.

Then ask, for example: "Use research-pod to start discovery for our purchase-request process." If a control is missing, check organisation permissions and the app version. Guidance: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills).

Build the Claude plugin ZIP from a checkout with `python3 scripts/skill_bundle.py export-plugin --plugin agensia-harness --format claude --output ./dist/plugins`.

## OpenAI Codex

```sh
codex plugin marketplace add meorajrul/agensia-plugins
codex plugin add agensia-harness@agensia-plugins
```

You can also install it from `/plugins` in Codex or the Plugins Directory in the ChatGPT desktop app. Restart Codex if skills do not appear.

**Name the skill in your request**, for example "Use make-pod to…". Codex CLI 0.176 and later shows the model skill names only, so a request that does not name the skill may not find it. To let Codex match descriptions too, set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` and restart.

 Upgrade with `codex plugin marketplace upgrade`.

Without the plugin, copy the three skill folders to `<project>/.agents/skills/` or `~/.agents/skills/`.

## ChatGPT

- **Skill ZIPs**: open the sidebar Plugins area, select Skills, choose Add and upload each skill ZIP. Review the imported instructions and enable each skill.
- **Desktop plugins**: after `codex plugin marketplace add meorajrul/agensia-plugins`, the desktop Plugins Directory can install the plugin (check your host's current docs).

Availability depends on plan and workspace policy. Newly uploaded skills can take a while to appear. Attaching a ZIP to an ordinary chat supplies context only and does not install the skill. Script execution and available Python packages in ChatGPT are not documented; run `podkit` locally if it does not run there. Guidance: [Skills and Plugins](https://learn.chatgpt.com/docs/skills-and-plugins) and [Build skills](https://learn.chatgpt.com/docs/build-skills).

## Gemini CLI

```sh
gemini skills install https://github.com/meorajrul/agensia-plugins.git --path plugins/agensia-harness/skills
```

This installs all three skills. Add `--scope workspace` for a single project. To update, reinstall (check your host's current docs).

To use the plugin as an extension, install from a local checkout (the GitHub URL install is not supported, because the extension manifest is not at the repository root):

```sh
gemini extensions install ./agensia-plugins/plugins/agensia-harness
```

## GitHub Copilot CLI and VS Code

Copilot CLI:

```sh
copilot plugin marketplace add meorajrul/agensia-plugins
copilot plugin install agensia-harness@agensia-plugins
```

VS Code: add `meorajrul/agensia-plugins` to the `chat.plugins.marketplaces` setting, or open `vscode://chat-plugin/install?source=meorajrul%2Fagensia-plugins&plugin=agensia-harness`. This route has not been confirmed end to end; check your host's current docs.

Alternatively copy the skills to `<project>/.github/skills/` or `<project>/.agents/skills/` (one location only).

## Cursor, Windsurf, Amp, OpenCode, Goose and Antigravity

Copy the three skill folders to `<project>/.agents/skills/` (project) or `~/.agents/skills/` (user), keeping each folder complete. Antigravity also reads `~/.gemini/config/skills/` for user skills. Amp offers `amp skill add <repository or path>`.

Cursor also loads root Agent Plugins manifests, and Antigravity has a plugin importer; both routes are unverified, so check your host's current docs. These vendors' documentation locations change often.

## Kiro

Copy the skill folders to `<project>/.kiro/skills/` or `~/.kiro/skills/`, or use Agent Steering & Skills → + → Import a skill with the GitHub URL of one skill subfolder (not the repository root). Kiro CLI 3.7.1 and later also reads `.agents/skills/`; its docs do not say this for the IDE.

## Hermes

```sh
hermes plugins install meorajrul/agensia-plugins --enable
```

Restart Hermes, then ask for a skill by its full name, such as `agensia-plugins:make-pod`. Hermes 0.19 does not list plugin skills by itself.

## Manual installation

1. Download and extract the skill ZIP.
2. Keep the complete skill folder: `SKILL.md`, `agents/`, `assets/`, `references/`, `scripts/` and `evals/`.
3. Put it directly inside the host's skill directory, for example `<project>/.agents/skills/research-pod/`. Avoid an extra nested level such as `research-pod/research-pod/`.
4. Start a fresh session and confirm the host lists the skill.

To update a manual install, replace the whole skill folder and keep your project documents elsewhere.

## Check it works

Ask for a local draft with a missing owner or source. The skill should keep missing facts open, stop at its first gate and ask for explicit approval, and refuse any production change. This is a smoke check, not a full evaluation.

## Production boundary

The skills tell the assistant never to create or push changes to production, on the target platform (Agensia or any other) or in any downstream system, including through connectors and delegated agents. This is an instruction, not a technical lock: give the assistant no production access. Platform operations need separate authorisation and verified non-production targets; unknown or mixed targets block dependent operations. Installing a skill grants no credentials or platform permissions.
