import random
import unittest
from datetime import datetime

from graph import ancestors, shortest_path, topological_order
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


class AncestorsTest(unittest.TestCase):
    def test_all_ancestors_once(self):
        commits = make_commits(a="", b="a", c="a", d="bc", e="d", f="a")
        self.assertEqual(ancestors(commits, "e"), ["d", "b", "c", "a"])

    def test_root_has_none(self):
        self.assertEqual(ancestors(make_commits(a="", b="a"), "a"), [])


class ShortestPathTest(unittest.TestCase):
    def test_goes_through_common_parent(self):
        self.assertEqual(shortest_path(make_commits(a="", b="a", c="a"), "b", "c"), ["b", "a", "c"])

    def test_same_commit(self):
        self.assertEqual(shortest_path(make_commits(a=""), "a", "a"), ["a"])

    def test_no_path(self):
        self.assertIsNone(shortest_path(make_commits(a="", b=""), "a", "b"))

    def test_tie_picks_smallest_text(self):
        # a에서 d까지 a->c->d와 a->b->d가 모두 두 칸이다. 부모를 c, b 순서로 적어도 b 쪽을 골라야 한다.
        commits = make_commits(a="", c="a", b="a", d="cb")
        self.assertEqual(shortest_path(commits, "a", "d"), ["a", "b", "d"])
        self.assertEqual(shortest_path(commits, "d", "a"), ["d", "b", "a"])

    def test_matches_brute_force(self):
        # 작은 무작위 그래프에서 모든 경로를 다 만들어 고른 답과 같은지 견준다.
        rng = random.Random(0)
        for _ in range(100):
            names = "abcdefg"
            commits = make_commits(**{n: rng.sample(names[:i], min(i, rng.randint(0, 2))) for i, n in enumerate(names)})
            for start in names:
                for goal in names:
                    self.assertEqual(shortest_path(commits, start, goal), brute_force(commits, start, goal))


def brute_force(commits, start, goal):
    """모든 경로를 만들어 (길이, 글자) 순으로 가장 앞선 것을 고른다."""
    best = None
    stack = [[start]]
    while stack:
        path = stack.pop()
        if path[-1] == goal:
            if best is None or (len(path), "->".join(path)) < (len(best), "->".join(best)):
                best = path
            continue
        for name in commits:
            linked = name in commits[path[-1]].parents or path[-1] in commits[name].parents
            if linked and name not in path:
                stack.append(path + [name])
    return best


if __name__ == "__main__":
    unittest.main()
