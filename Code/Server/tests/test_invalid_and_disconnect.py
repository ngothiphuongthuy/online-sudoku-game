import os
import sys
import unittest

SERVER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE_DIR = os.path.dirname(SERVER_DIR)
for p in (SERVER_DIR, CODE_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from room_manager import Room


class DummyClient:
    def __init__(self, username):
        self.username = username
        self.room_code = "9999"


class TestInvalidMoves(unittest.TestCase):
    def test_reject_move_before_game_start(self):
        room = Room("9999", "Easy")
        room.players = [DummyClient("Alice"), DummyClient("Bob")]
        ok, _ = room.validate_move("Alice", 0, 0, 5)
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
