import random
import unittest
from datetime import datetime, timedelta

from repository import Commit
from sorting import insertion_sort, merge_sort


def make_commit(number, author, minutes):
    return Commit(f"{number:06d}", "message", author, datetime(2026, 1, 1) + timedelta(minutes=minutes), ())


class SortingTest(unittest.TestCase):
    def setUp(self):
        # 만든 순서와 시각 순서를 일부러 다르게 둔다.
        self.commits = [make_commit(1, "Carol", 30), make_commit(2, "Alice", 10),
                        make_commit(3, "Bob", 20), make_commit(4, "Alice", 0)]

    def hashes(self, key):
        return [int(commit.hash) for commit in merge_sort(self.commits, key)]

    def test_by_date(self):
        self.assertEqual(self.hashes(lambda commit: commit.timestamp), [4, 2, 3, 1])

    def test_by_author_keeps_order_on_tie(self):
        self.assertEqual(self.hashes(lambda commit: commit.author), [2, 4, 3, 1])

    def test_input_is_not_changed(self):
        before = list(self.commits)
        merge_sort(self.commits, lambda commit: commit.author)
        self.assertEqual(self.commits, before)

    def test_empty_and_single(self):
        self.assertEqual(merge_sort([], abs), [])
        self.assertEqual(merge_sort([5], abs), [5])

    def test_random_input_is_ordered_and_stable(self):
        rng = random.Random(0)
        for size in range(60):
            items = [(rng.randint(0, 9), index) for index in range(size)]
            for sort in (merge_sort, insertion_sort):
                result = sort(items, lambda item: item[0])
                self.assertEqual(set(result), set(items))
                self.assertEqual(len(result), size)
                # 값이 같으면 원래 번호가 커져야 하므로, 두 칸을 함께 견주면 정렬과 안정성이 한 번에 확인된다.
                self.assertTrue(all(a < b for a, b in zip(result, result[1:])))


if __name__ == "__main__":
    unittest.main()
