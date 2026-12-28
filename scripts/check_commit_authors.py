#!/usr/bin/env python3
"""Fail when a commit credits an AI assistant's account instead of the maintainer.

Usage: python3 scripts/check_commit_authors.py BASE..HEAD

Checks the author, the committer and every Co-authored-by line. It looks at
email addresses only, so a person who is called Claude is not affected.
"""

from __future__ import annotations

import re
import subprocess
import sys

BLOCKED = re.compile(
    r"@anthropic\.com$|^(?:\d+\+)?claude(?:\[bot\])?@users\.noreply\.github\.com$",
    re.IGNORECASE,
)
CO_AUTHOR = re.compile(r"^\s*co-authored-by:.*?<([^<>]+)>\s*$", re.IGNORECASE | re.MULTILINE)


def is_blocked(email: str) -> bool:
    return bool(BLOCKED.search(email.strip()))


def problems(author: str, committer: str, message: str) -> list[str]:
    """Return each credit in one commit that uses a blocked address."""
    credits = [("author", author), ("committer", committer)]
    credits += [("co-author", email) for email in CO_AUTHOR.findall(message)]
    return [f"{role} <{email.strip()}>" for role, email in credits if is_blocked(email)]


def read_commits(revision_range: str) -> list[tuple[str, str, str, str]]:
    result = subprocess.run(
        ["git", "log", "-z", "--format=%h%x1f%ae%x1f%ce%x1f%B", "--end-of-options", revision_range],
        check=True, capture_output=True, encoding="utf-8", errors="replace",
    )
    return [tuple(entry.split("\x1f", 3)) for entry in result.stdout.split("\0") if entry]


def main(argv: list[str]) -> int:
    if len(argv) != 1 or ".." not in argv[0]:
        print("Usage: python3 scripts/check_commit_authors.py BASE..HEAD", file=sys.stderr)
        return 2
    try:
        commits = read_commits(argv[0])
    except subprocess.CalledProcessError as error:
        print(f"Could not read the commits: {error.stderr.strip()}", file=sys.stderr)
        return 2
    found = [(commit, item) for commit, *rest in commits for item in problems(*rest)]
    for commit, item in found:
        print(f"ERROR {commit}: {item}")
    if found:
        print("Commit with the maintainer account and remove AI co-author lines. See AGENTS.md.")
        return 1
    print(f"Checked {len(commits)} commit(s): no AI assistant credited.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
