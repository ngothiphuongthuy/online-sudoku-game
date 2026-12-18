import random
from Shared.constants import DIFFICULTY_REMOVALS


class SudokuLogic:
    @staticmethod
    def is_valid(board, r: int, c: int, val: int) -> bool:
        if val in board[r]:
            return False
        if any(board[i][c] == val for i in range(9)):
            return False
        br, bc = (r // 3) * 3, (c // 3) * 3
        for i in range(br, br + 3):
            for j in range(bc, bc + 3):
                if board[i][j] == val:
                    return False
        return True

    def _fill(self, board, pos: int = 0) -> bool:
        if pos == 81:
            return True
        r, c = divmod(pos, 9)
        nums = list(range(1, 10))
        random.shuffle(nums)
        for n in nums:
            if self.is_valid(board, r, c, n):
                board[r][c] = n
                if self._fill(board, pos + 1):
                    return True
                board[r][c] = 0
        return False

    def generate(self, difficulty: str = "Easy"):
        solution = [[0] * 9 for _ in range(9)]
        self._fill(solution)
        puzzle = [row[:] for row in solution]
        removals = DIFFICULTY_REMOVALS.get(difficulty, 36)
        coords = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(coords)
        for r, c in coords[:removals]:
            puzzle[r][c] = 0
        return puzzle, solution
