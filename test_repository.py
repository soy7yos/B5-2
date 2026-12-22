import unittest
from dataclasses import FrozenInstanceError
from datetime import datetime

from repository import CommitStore, RepositoryError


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


if __name__ == "__main__":
    unittest.main()
