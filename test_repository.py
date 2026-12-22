import unittest
from dataclasses import FrozenInstanceError
from datetime import datetime

from graph import ancestors
from repository import CommitStore, Repository, RepositoryError


class CommitStoreTest(unittest.TestCase):
    def setUp(self):
        self.store = CommitStore()

    def test_commit_has_five_fields(self):
        commit = self.store.add("Initial commit", "Alice")
        self.assertEqual(commit.hash, "000001")
        self.assertEqual(commit.message, "Initial commit")
        self.assertEqual(commit.author, "Alice")
        self.assertIsInstance(commit.timestamp, datetime)
        self.assertEqual(commit.parents, ())

    def test_hashes_are_unique(self):
        hashes = {self.store.add("same message", "Alice").hash for _ in range(1000)}
        self.assertEqual(len(hashes), 1000)

    def test_parent_link_and_lookup(self):
        first = self.store.add("first", "Alice")
        second = self.store.add("second", "Alice", [first.hash])
        self.assertEqual(self.store.get(second.hash).parents, (first.hash,))

    def test_unknown_commit(self):
        with self.assertRaisesRegex(RepositoryError, "Unknown commit: 999999"):
            self.store.get("999999")

    def test_unknown_parent_is_not_saved(self):
        with self.assertRaises(RepositoryError):
            self.store.add("orphan", "Alice", ["999999"])
        self.assertEqual(self.store.commits, {})

    def test_parents_cannot_change(self):
        commit = self.store.add("first", "Alice")
        with self.assertRaises(FrozenInstanceError):
            commit.parents = (commit.hash,)


class RepositoryTest(unittest.TestCase):
    def setUp(self):
        self.repo = Repository()
        self.repo.init("Alice")

    def test_init_sets_main_head_and_user(self):
        self.assertEqual(self.repo.branches, {"main": None})
        self.assertEqual(self.repo.head, "main")
        self.assertEqual(self.repo.user, "Alice")

    def test_init_again_changes_only_user(self):
        first = self.repo.commit("first")
        self.assertFalse(self.repo.init("Bob"))
        second = self.repo.commit("second")
        self.assertEqual((first.author, second.author), ("Alice", "Bob"))
        self.assertEqual(second.parents, (first.hash,))

    def test_commit_moves_only_current_branch(self):
        first = self.repo.commit("first")
        self.repo.create_branch("feature")
        self.assertEqual(self.repo.head, "main")
        self.repo.switch("feature")
        second = self.repo.commit("second")
        self.assertEqual(second.parents, (first.hash,))
        self.assertEqual(self.repo.branches, {"main": first.hash, "feature": second.hash})

    def test_branch_without_commit_makes_second_root(self):
        self.repo.create_branch("empty")
        self.repo.commit("root on main")
        self.repo.switch("empty")
        self.assertEqual(self.repo.commit("root on empty").parents, ())

    def test_branch_errors(self):
        with self.assertRaisesRegex(RepositoryError, "Branch already exists: main"):
            self.repo.create_branch("main")
        with self.assertRaisesRegex(RepositoryError, "Unknown branch: nope"):
            self.repo.switch("nope")
        self.assertEqual(self.repo.head, "main")

    def test_merge_has_two_parents(self):
        base = self.repo.commit("base")
        self.repo.create_branch("feature")
        left = self.repo.commit("left")
        self.repo.switch("feature")
        right = self.repo.commit("right")
        self.repo.switch("main")
        merged = self.repo.merge("feature")
        self.assertEqual(merged.parents, (left.hash, right.hash))
        self.assertEqual(self.repo.branches, {"main": merged.hash, "feature": right.hash})
        self.assertEqual(self.repo.index.search_keyword("merge feature"), [merged.hash])
        self.assertEqual(set(ancestors(self.repo.store.commits, merged.hash)), {base.hash, left.hash, right.hash})

    def test_nothing_to_merge(self):
        self.repo.create_branch("empty")
        self.assertIsNone(self.repo.merge("empty"))
        self.repo.commit("base")
        self.repo.create_branch("old")
        self.repo.commit("next")
        for name in ("main", "old", "empty"):
            self.assertIsNone(self.repo.merge(name))
        self.assertEqual(len(self.repo.store.commits), 2)
        with self.assertRaisesRegex(RepositoryError, "Unknown branch: nope"):
            self.repo.merge("nope")


if __name__ == "__main__":
    unittest.main()
