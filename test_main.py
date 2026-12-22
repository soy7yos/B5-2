import subprocess
import sys
import unittest
from pathlib import Path

from main import execute
from repository import Repository


class CommandTest(unittest.TestCase):
    def setUp(self):
        self.repo = Repository()

    def run_all(self, *lines):
        """명령을 차례로 실행하고 마지막 출력만 돌려준다."""
        for line in lines:
            output = execute(self.repo, line)
        return output

    def test_init(self):
        self.assertEqual(self.run_all('INIT "Alice Kim"'),
                         "Initialized repository.\nCurrent branch: main\nCurrent user: Alice Kim")

    def test_command_ignores_case(self):
        self.assertEqual(self.run_all("InIt Alice", 'CoMmIt "First"'), "[main 000001] First")

    def test_commit_goes_to_switched_branch(self):
        output = self.run_all("init Alice", "commit first", "branch feature", "switch feature", "commit second")
        self.assertEqual(output, "[feature 000002] second")
        log = self.run_all("log")
        self.assertRegex(log, r"commit 000001 \(Alice, \d{4}-\d\d-\d\d \d\d:\d\d:\d\d\) \[main\]\nfirst\n")
        self.assertRegex(log, r"commit 000002 \(Alice, .+\) \[feature\]\nsecond$")

    def test_path_and_ancestors(self):
        self.run_all("init Alice", "branch other", "commit a", "commit b", "switch other", "commit c")
        self.assertEqual(self.run_all("path 000002 000001"), "Path: 000002 -> 000001")
        self.assertEqual(self.run_all("path 000001 000003"), "No path")
        self.assertEqual(self.run_all("ancestors 000002"), "Ancestors:\n- 000001: a")
        self.assertEqual(self.run_all("ancestors 000001"), "No ancestors.")

    def test_search(self):
        self.run_all('init "Alice Kim"', 'commit "Add login"', 'commit "Fix login"')
        self.assertEqual(self.run_all("search LOGIN"), "Found 2 commits:\n- 000001: Add login\n- 000002: Fix login")
        self.assertEqual(self.run_all('search --author="Alice Kim"').splitlines()[0], "Found 2 commits:")
        self.assertEqual(self.run_all("search log"), "Found 0 commits.")

    def test_log_sort_by_author(self):
        self.run_all("init Zoe", "commit a", "init Adam", "commit b", "init Zoe", "commit c")
        lines = self.run_all("log --sort-by=author").splitlines()
        self.assertEqual(lines[1::2], ["b", "a", "c"])
        self.assertEqual(self.run_all("log --sort-by=date").splitlines()[1::2], ["a", "b", "c"])

    def test_merge_and_tie_path(self):
        self.run_all("init Alice", "commit base", "branch feature", "commit left", "switch feature", "commit right")
        self.assertEqual(self.run_all("switch main", "merge feature"),
                         "[main 000004] Merge feature into main\nParents: 000002, 000003")
        self.assertEqual(self.run_all("path 000001 000004"), "Path: 000001 -> 000002 -> 000004")
        self.assertEqual(self.run_all("merge feature"), "Nothing to merge.")

    def test_error_messages(self):
        self.assertEqual(self.run_all("log"), "Not initialized")
        self.run_all("init Alice")
        cases = {
            "hello": "Unknown command: hello",
            "commit": "Invalid args",
            "commit two words": "Invalid args",
            'commit ""': "Invalid args",
            'commit "not closed': "Invalid args",
            "log --sort-by=name": "Invalid args",
            "search --author=": "Invalid args",
            "search --name=Alice": "Invalid args",
            "switch nope": "Unknown branch: nope",
            "branch main": "Branch already exists: main",
            "ancestors 999999": "Unknown commit: 999999",
            "path 999999 999998": "Unknown commit: 999999",
        }
        for line, expected in cases.items():
            with self.subTest(line=line):
                self.assertEqual(self.run_all(line), expected)
        self.assertEqual(self.repo.store.commits, {})

    def test_blank_line_prints_nothing(self):
        self.assertEqual(self.run_all("   "), "")


class ReplTest(unittest.TestCase):
    def test_prompt_error_and_quit(self):
        main_py = Path(__file__).with_name("main.py")
        for word in ("exit", "QUIT"):
            result = subprocess.run([sys.executable, str(main_py)], input=f"oops\ninit Alice\n{word}\nlog\n",
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.count("mini-git> "), 3)
            self.assertIn("Unknown command: oops", result.stdout)
            self.assertIn("Initialized repository.", result.stdout)


if __name__ == "__main__":
    unittest.main()
