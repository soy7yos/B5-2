import tempfile
import unittest
from pathlib import Path

from diff import diff_lines
from main import execute
from repository import Repository


class DiffLinesTest(unittest.TestCase):
    def marks(self, old, new):
        return ["".join(pair) for pair in diff_lines(list(old), list(new))]

    def test_added_removed_common(self):
        self.assertEqual(self.marks("abc", "axc"), [" a", "-b", "+x", " c"])

    def test_line_inserted_at_top(self):
        self.assertEqual(self.marks("abc", "xabc"), ["+x", " a", " b", " c"])

    def test_empty_sides(self):
        self.assertEqual(self.marks("", ""), [])
        self.assertEqual(self.marks("ab", ""), ["-a", "-b"])
        self.assertEqual(self.marks("", "ab"), ["+a", "+b"])

    def test_both_files_can_be_rebuilt(self):
        old, new = "abcbdab", "bdcaba"
        result = diff_lines(list(old), list(new))
        self.assertEqual("".join(line for mark, line in result if mark != "+"), old)
        self.assertEqual("".join(line for mark, line in result if mark != "-"), new)
        self.assertEqual(sum(mark == " " for mark, _ in result), 4)  # 이 두 글의 LCS 길이는 4다


class DiffCommandTest(unittest.TestCase):
    def test_diff_works_before_init(self):
        with tempfile.TemporaryDirectory() as folder:
            old, new = Path(folder, "old file.txt"), Path(folder, "new.txt")
            old.write_text("제목\n지울 줄\n", encoding="utf-8")
            new.write_text("제목\n더한 줄\n", encoding="utf-8")
            self.assertEqual(execute(Repository(), f'diff "{old}" "{new}"'), "  제목\n- 지울 줄\n+ 더한 줄")
            self.assertEqual(execute(Repository(), f'diff "{new}" "{folder}/none.txt"'),
                             f"Cannot read file: {folder}/none.txt")


if __name__ == "__main__":
    unittest.main()
