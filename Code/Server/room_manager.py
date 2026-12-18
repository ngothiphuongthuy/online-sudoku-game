import random
import threading
import time
from Shared.constants import DIFFICULTY_REMOVALS
from sudoku_logic import SudokuLogic


class Room:
    def __init__(self, code: str, difficulty: str = "Easy"):
        self.code = code
        self.difficulty = difficulty
        self.players = []
        self.ready = set()
        self.puzzle = []
        self.solution = []
        self.board = []
        self.turn_idx = 0
        self.scores = {}
        self.mistakes = {}
        self.started_at = None
        self.status = "waiting"

    def snapshot(self) -> dict:
        names = [p.username for p in self.players]
        turn_name = names[self.turn_idx] if self.status == "playing" and names else None
        return {
            "room_code": self.code,
            "difficulty": self.difficulty,
            "players": names,
            "ready": list(self.ready),
            "status": self.status,
            "turn": turn_name,
            "scores": dict(self.scores),
            "mistakes": dict(self.mistakes),
        }

    def validate_move(self, player_name: str, r: int, c: int, val: int):
        if self.status != "playing":
            return False, "Match has not started or has already ended."
        if len(self.players) < 2:
            return False, "Waiting for 2 players."
        current = self.players[self.turn_idx].username
        if player_name != current:
            return False, f"It is {current}'s turn."
        if not (0 <= r < 9 and 0 <= c < 9):
            return False, "Cell coordinates out of range."
        if self.puzzle[r][c] != 0:
            return False, "Fixed puzzle cell cannot be modified."
        if not (0 <= val <= 9):
            return False, "Value must be between 0 and 9."
        return True, ""


class RoomManager:
    def __init__(self):
        self.rooms = {}
        self.lock = threading.Lock()
        self.logic = SudokuLogic()

    def create_room(self, client, difficulty: str = "Easy") -> Room:
        if difficulty not in DIFFICULTY_REMOVALS:
            difficulty = "Easy"
        with self.lock:
            code = str(random.randint(1000, 9999))
            while code in self.rooms:
                code = str(random.randint(1000, 9999))
            room = Room(code, difficulty)
            room.players.append(client)
            room.scores[client.username] = 0
            room.mistakes[client.username] = 0
            self.rooms[code] = room
            client.room_code = code
            return room

    def join_room(self, client, code: str):
        with self.lock:
            room = self.rooms.get(code)
            if not room:
                return None, f"Room {code} not found."
            if len(room.players) >= 2:
                return None, "Room is already full."
            if any(p.username == client.username for p in room.players):
                return None, "Name already exists in this room."
            room.players.append(client)
            room.scores[client.username] = 0
            room.mistakes[client.username] = 0
            client.room_code = code
            return room, ""

    def get_room(self, code: str):
        with self.lock:
            return self.rooms.get(code)

    def start_match(self, room: Room):
        puzzle, solution = self.logic.generate(room.difficulty)
        room.puzzle = puzzle
        room.solution = solution
        room.board = [row[:] for row in puzzle]
        room.turn_idx = 0
        room.started_at = time.time()
        room.status = "playing"
        for p in room.players:
            room.scores[p.username] = 0
            room.mistakes[p.username] = 0

    def remove_client(self, client):
        with self.lock:
            code = client.room_code
            if not code or code not in self.rooms:
                return None
            room = self.rooms[code]
            if client in room.players:
                room.players.remove(client)
            room.ready.discard(client.username)
            client.room_code = None
            if not room.players:
                del self.rooms[code]
                return None
            room.status = "waiting"
            room.turn_idx = 0
            return room
