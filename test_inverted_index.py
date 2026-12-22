import unittest

from repository import Repository


class InvertedIndexTest(unittest.TestCase):
    def setUp(self):
        self.repo = Repository()
        self.repo.init("Alice")
        self.repo.commit("Initial commit")
        self.repo.commit("Add login feature")
        self.repo.init("Bob")
        self.repo.commit("Fix LOGIN bug")
        self.index = self.repo.index

    def test_found_right_after_commit(self):
        self.assertEqual(self.index.search_keyword("payment"), [])
        commit = self.repo.commit("Add payment feature")
        self.assertEqual(self.index.search_keyword("payment"), [commit.hash])

    def test_keyword_ignores_case(self):
        self.assertEqual(self.index.search_keyword("Login"), ["000002", "000003"])

    def test_whole_word_only(self):
        self.assertEqual(self.index.search_keyword("log"), [])

    def test_several_words_must_all_match(self):
        self.assertEqual(self.index.search_keyword("feature login"), ["000002"])
        self.assertEqual(self.index.search_keyword("login nothing"), [])

    def test_repeated_word_is_listed_once(self):
        commit = self.repo.commit("test test TEST")
        self.assertEqual(self.index.search_keyword("test"), [commit.hash])

    def test_author(self):
        self.assertEqual(self.index.search_author("Alice"), ["000001", "000002"])
        self.assertEqual(self.index.search_author("Bob"), ["000003"])
        self.assertEqual(self.index.search_author("alice"), [])

    def test_result_is_a_copy(self):
        self.index.search_keyword("login").clear()
        self.assertEqual(self.index.search_keyword("login"), ["000002", "000003"])


if __name__ == "__main__":
    unittest.main()
