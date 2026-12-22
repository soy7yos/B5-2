import unittest
from datetime import datetime

from graph import topological_order
from repository import Commit


def make_commits(**parents):
    """make_commits(b="a")처럼 커밋 이름과 부모 이름들로 hash -> Commit 표를 만든다."""
    return {name: Commit(name, name, "Alice", datetime(2026, 1, 1), tuple(names)) for name, names in parents.items()}


class TopologicalOrderTest(unittest.TestCase):
    def assert_parents_first(self, commits):
        order = topological_order(commits)
        self.assertEqual(len(order), len(commits))
        self.assertEqual(set(order), set(commits))
        for commit in commits.values():
            for parent in commit.parents:
                self.assertLess(order.index(parent), order.index(commit.hash))

    def test_empty(self):
        self.assertEqual(topological_order({}), [])

    def test_branches(self):
        self.assert_parents_first(make_commits(a="", b="a", c="a", d="b", e="c"))

    def test_two_parents(self):
        self.assert_parents_first(make_commits(a="", b="a", c="b", d="a", e="cd"))

    def test_stored_in_reverse(self):
        self.assert_parents_first(make_commits(e="cd", d="a", c="b", b="a", a=""))

    def test_two_roots(self):
        self.assert_parents_first(make_commits(a="", b="", c="b"))


if __name__ == "__main__":
    unittest.main()
