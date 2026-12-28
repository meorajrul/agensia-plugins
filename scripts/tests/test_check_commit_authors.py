import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_commit_authors as check

PERSON = "person@example.com"


class CommitAuthorTests(unittest.TestCase):
    def test_person_passes(self):
        self.assertEqual(check.problems(PERSON, "noreply@github.com", "fix: a thing"), [])

    def test_author_and_committer_are_checked(self):
        found = check.problems("noreply@anthropic.com", "NoReply@Anthropic.com", "fix")
        self.assertEqual(len(found), 2)

    def test_co_author_lines_are_checked(self):
        message = "fix\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n"
        self.assertEqual(check.problems(PERSON, PERSON, message), ["co-author <noreply@anthropic.com>"])
        windows = message.replace("\n", "\r\n")
        self.assertEqual(len(check.problems(PERSON, PERSON, windows)), 1)

    def test_github_accounts(self):
        self.assertTrue(check.is_blocked("81847+claude@users.noreply.github.com"))
        self.assertTrue(check.is_blocked("209825114+claude[bot]@users.noreply.github.com"))
        self.assertFalse(check.is_blocked("12+claudette@users.noreply.github.com"))
        self.assertFalse(check.is_blocked("jean-claude@example.com"))

    def test_human_co_author_and_plain_mention_pass(self):
        message = "docs: Claude Code setup\n\nCo-authored-by: Claude Martin <claude.martin@example.com>"
        self.assertEqual(check.problems(PERSON, PERSON, message), [])

    def test_bad_arguments(self):
        self.assertEqual(check.main([]), 2)
        self.assertEqual(check.main(["HEAD"]), 2)


if __name__ == "__main__":
    unittest.main()
