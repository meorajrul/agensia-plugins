# Install Agensia Harness

Agensia Harness has three skills: `research-pod` (Step 1), `spec-pod` (Step 2) and `make-pod` (Step 3). Install the plugin to get all three, or install individual skills.

## Claude Code (recommended)

```sh
claude plugin marketplace add meorajrul/agensia-plugins
claude plugin install agensia-harness@agensia-plugins
```

Inside a session the same works as `/plugin marketplace add meorajrul/agensia-plugins` and `/plugin install agensia-harness@agensia-plugins`. The skills then appear as `/agensia-harness:research-pod`, `/agensia-harness:spec-pod` and `/agensia-harness:make-pod`.

To update, use the `/plugin` panel in Claude Code.

## Download ZIPs

Installable ZIPs are published on [GitHub Releases](https://github.com/meorajrul/agensia-plugins/releases/latest). From release 1.4.0 each release provides:

| ZIP | Use for |
|---|---|
| `research-pod.zip`, `spec-pod.zip`, `make-pod.zip` | One skill each, for custom-skill upload in Claude or ChatGPT, or a manual skill folder |
| `agensia-harness-plugin.zip` | The whole plugin, for hosts that support Agent Plugins v1 (not for custom-skill upload) |

Each skill folder is self-contained and includes `scripts/podkit.py`, the project toolkit. It needs Python 3.10+ and PyYAML (`pip install pyyaml`). Without it the skills still work by hand and record that checks were not run.

## Claude Desktop

1. Download the skill ZIPs you need and keep them zipped.
2. Enable **Code execution and file creation** under Settings → Capabilities, if required. Your organisation may control this.
3. Open **Customize → Skills → + → Create skill → Upload a skill** and upload each ZIP, then enable it.
4. Start a chat and ask, for example: "Use research-pod to start discovery for our purchase-request process."

If the upload control is missing, check organisation permissions and the app version. Official guidance: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

## ChatGPT Desktop

1. Download the skill ZIPs and keep them zipped.
2. Open the app's Plugins area, select Skills, use its add/upload control, review the imported instructions and enable each skill.
3. Select the skill with the skill picker or an `@` mention and describe your process.

Labels and availability depend on the app version, account and workspace policy. Attaching a ZIP to an ordinary chat supplies context only; it does not install the skill. Official guidance: [Skills and Plugins](https://learn.chatgpt.com/docs/skills-and-plugins) and [Build skills](https://learn.chatgpt.com/docs/build-skills).

## Manual installation (local skill hosts)

1. Download and extract the skill ZIP.
2. Keep the complete skill folder: `SKILL.md`, `assets/`, `references/`, `scripts/` and `evals/`.
3. Put the folder directly inside the host's skill directory, for example `<project>/.claude/skills/research-pod/` for Claude Code or `<project>/.agents/skills/research-pod/` for Codex. Avoid an extra nested level such as `research-pod/research-pod/`.
4. Start a fresh session and confirm the host lists the skill.

## Check it works

Ask for a local draft with a missing owner or source. The skill should keep missing facts open, stop at its first gate and ask for explicit approval, and refuse any production change. This is a smoke check, not a full evaluation.

When updating a manual install, replace the whole skill folder and keep your project documents elsewhere. Remove older duplicate installs so the host does not pick the wrong one.

## Production boundary

The skills never create or push changes to Agensia production, including through connectors and delegated agents. Platform operations need separate authorisation and verified non-production targets; unknown or mixed targets block dependent operations. Installing a skill grants no credentials or platform permissions.
