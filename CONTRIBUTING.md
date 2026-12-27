# Contributing

Thank you for helping. Small, focused changes are easiest to review.

1. **Report a problem:** open an issue with what you did, what happened and what you expected. Remove client names and private data.
2. **Change a skill or guide:** edit the files in `plugins/agensia-harness/skills/`. Keep examples fictional and credit every outside source in `ATTRIBUTION.md`.
3. **Change `podkit`:** edit `shared/podkit/` only, then run `python3 scripts/sync_podkit.py`. Each skill carries its own copy so that it can be installed alone.
4. **Add a test** for a change in behaviour, and a line in `CHANGELOG.md` when users will notice it.
5. **Run the checks** before you open a pull request (Python 3.10 or later):

```sh
python3 -m pip install -r scripts/requirements.txt
python3 scripts/sync_podkit.py --check
python3 scripts/thinking_frameworks.py --check
python3 scripts/skill_bundle.py docs
python3 scripts/skill_bundle.py validate
python3 -m unittest discover -s scripts/tests
```

Contributions are accepted under the [Apache License 2.0](LICENSE). [AGENTS.md](AGENTS.md) has the detailed rules for people and AI assistants. Report security problems privately: see [SECURITY.md](SECURITY.md).
