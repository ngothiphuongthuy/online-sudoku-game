import os
import sys
import unittest

SERVER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE_DIR = os.path.dirname(SERVER_DIR)
for p in (SERVER_DIR, CODE_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from sudoku_logic import SudokuLogic


class TestSudokuStress(unittest.TestCase):
    def test_generate_multiple_boards(self):
        logic = SudokuLogic()
        for _ in range(10):
            puzzle, solution = logic.generate("Hard")
            empty_count = sum(1 for r in range(9) for c in range(9) if puzzle[r][c] == 0)
            self.assertEqual(empty_count, 54)
            self.assertEqual(len(solution), 9)


if __name__ == "__main__":
    unittest.main()
