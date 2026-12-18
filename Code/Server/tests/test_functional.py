import os
import sys
import unittest

SERVER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE_DIR = os.path.dirname(SERVER_DIR)
for p in (SERVER_DIR, CODE_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from sudoku_logic import SudokuLogic
from room_manager import Room


class TestSudokuFunctional(unittest.TestCase):
    def test_generate_valid_solution(self):
        puzzle, solution = SudokuLogic().generate("Easy")
        self.assertEqual(len(puzzle), 9)
        self.assertEqual(len(solution), 9)
        for r in range(9):
            self.assertEqual(set(solution[r]), set(range(1, 10)))
        for c in range(9):
            self.assertEqual({solution[r][c] for r in range(9)}, set(range(1, 10)))

    def test_room_snapshot(self):
        room = Room("1234", "Medium")
        snap = room.snapshot()
        self.assertEqual(snap["room_code"], "1234")
        self.assertEqual(snap["difficulty"], "Medium")
        self.assertEqual(snap["status"], "waiting")


if __name__ == "__main__":
    unittest.main()
