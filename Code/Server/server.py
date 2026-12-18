import socket
import threading
import time
from Shared.constants import (
    DIFFICULTY_REMOVALS,
    MSG_BOARD_UPDATE,
    MSG_CREATE_ROOM,
    MSG_ERROR,
    MSG_GAME_OVER,
    MSG_GAME_START,
    MSG_JOIN_ROOM,
    MSG_LOGIN,
    MSG_LOGIN_OK,
    MSG_MOVE,
    MSG_MOVE_REJECTED,
    MSG_OPPONENT_LEFT,
    MSG_READY,
    MSG_ROOM_JOINED,
    MSG_ROOM_UPDATE,
    MSG_SET_DIFFICULTY,
)
from client_handler import ClientHandler
from config import DB_PATH, SERVER_HOST, SERVER_PORT
from database import Database
from logger import get_logger
from room_manager import RoomManager


class SudokuServer:
    def __init__(self, host: str = SERVER_HOST, port: int = SERVER_PORT, db_path: str = DB_PATH):
        self.host = host
        self.port = port
        self.logger = get_logger()
        self.db = Database(db_path)
        self.room_manager = RoomManager()
        self.clients = []
        self.lock = threading.Lock()
        self.sock = None
        self.running = False

    def start(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((self.host, self.port))
        self.sock.listen(32)
        self.running = True
        self.logger.info("Sudoku TCP Server listening on %s:%d", self.host, self.port)

        while self.running:
            try:
                conn, addr = self.sock.accept()
            except OSError:
                break
            handler = ClientHandler(conn, addr, self)
            with self.lock:
                self.clients.append(handler)
            handler.start()

    def stop(self):
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass

    def _broadcast_room(self, room, payload: dict):
        for p in list(room.players):
            p.send(payload)

    def handle_message(self, client: ClientHandler, msg: dict):
        mtype = msg.get("type")
        self.logger.info("RECV [%s] from %s: %s", mtype, client.username or client.addr, msg)

        if mtype == MSG_LOGIN:
            username = str(msg.get("username", "")).strip()[:20]
            if not username:
                client.send({"type": MSG_ERROR, "message": "Username cannot be empty."})
                return
            client.username = username
            self.db.register_user(username)
            client.send({"type": MSG_LOGIN_OK, "username": username})

        elif mtype == MSG_CREATE_ROOM:
            if not client.username:
                client.send({"type": MSG_ERROR, "message": "Please login first."})
                return
            diff = msg.get("difficulty", "Easy")
            room = self.room_manager.create_room(client, diff)
            snap = room.snapshot()
            client.send({"type": MSG_ROOM_JOINED, **snap})
            self._broadcast_room(room, {"type": MSG_ROOM_UPDATE, **snap})

        elif mtype == MSG_JOIN_ROOM:
            if not client.username:
                client.send({"type": MSG_ERROR, "message": "Please login first."})
                return
            code = str(msg.get("room_code", "")).strip()
            room, err = self.room_manager.join_room(client, code)
            if err:
                client.send({"type": MSG_ERROR, "message": err})
                return
            snap = room.snapshot()
            client.send({"type": MSG_ROOM_JOINED, **snap})
            self._broadcast_room(room, {"type": MSG_ROOM_UPDATE, **snap})

        elif mtype == MSG_SET_DIFFICULTY:
            room = self.room_manager.get_room(client.room_code)
            if room and room.status == "waiting":
                diff = msg.get("difficulty", "Easy")
                if diff in DIFFICULTY_REMOVALS:
                    room.difficulty = diff
                    self._broadcast_room(room, {"type": MSG_ROOM_UPDATE, **room.snapshot()})

        elif mtype == MSG_READY:
            room = self.room_manager.get_room(client.room_code)
            if not room:
                return
            room.ready.add(client.username)
            self._broadcast_room(room, {"type": MSG_ROOM_UPDATE, **room.snapshot()})

            if len(room.players) == 2 and len(room.ready) == 2 and room.status == "waiting":
                self.room_manager.start_match(room)
                self._broadcast_room(
                    room,
                    {
                        "type": MSG_GAME_START,
                        "room_code": room.code,
                        "difficulty": room.difficulty,
                        "puzzle": room.puzzle,
                        "board": room.board,
                        "players": [p.username for p in room.players],
                        "turn": room.players[0].username,
                        "scores": room.scores,
                        "mistakes": room.mistakes,
                    },
                )

        elif mtype == MSG_MOVE:
            room = self.room_manager.get_room(client.room_code)
            if not room:
                return
            try:
                r = int(msg.get("row", -1))
                c = int(msg.get("col", -1))
                val = int(msg.get("val", -1))
            except (TypeError, ValueError):
                client.send({"type": MSG_MOVE_REJECTED, "reason": "Move values must be integers."})
                return

            ok, reason = room.validate_move(client.username, r, c, val)
            if not ok:
                client.send({"type": MSG_MOVE_REJECTED, "reason": reason})
                return

            room.board[r][c] = val
            is_correct = val != 0 and val == room.solution[r][c]
            is_wrong = val != 0 and val != room.solution[r][c]

            if is_correct:
                room.scores[client.username] += 10
            elif is_wrong:
                room.mistakes[client.username] += 1
                room.scores[client.username] = max(0, room.scores[client.username] - 5)

            if room.board == room.solution:
                room.status = "finished"
                duration = int(time.time() - (room.started_at or time.time()))
                p1, p2 = room.players[0].username, room.players[1].username
                winner = max(room.scores, key=lambda k: room.scores[k])
                self.db.record_match(room.code, p1, p2, winner, room.difficulty, duration)
                self._broadcast_room(
                    room,
                    {
                        "type": MSG_BOARD_UPDATE,
                        "row": r,
                        "col": c,
                        "val": val,
                        "wrong": is_wrong,
                        "board": room.board,
                        "turn": None,
                        "scores": room.scores,
                        "mistakes": room.mistakes,
                        "by": client.username,
                    },
                )
                self._broadcast_room(
                    room,
                    {
                        "type": MSG_GAME_OVER,
                        "winner": winner,
                        "scores": room.scores,
                        "mistakes": room.mistakes,
                        "duration_sec": duration,
                        "difficulty": room.difficulty,
                    },
                )
            else:
                if val != 0:
                    room.turn_idx = (room.turn_idx + 1) % 2
                self._broadcast_room(
                    room,
                    {
                        "type": MSG_BOARD_UPDATE,
                        "row": r,
                        "col": c,
                        "val": val,
                        "wrong": is_wrong,
                        "board": room.board,
                        "turn": room.players[room.turn_idx].username,
                        "scores": room.scores,
                        "mistakes": room.mistakes,
                        "by": client.username,
                    },
                )

    def disconnect_client(self, client: ClientHandler):
        with self.lock:
            if client in self.clients:
                self.clients.remove(client)
        room = self.room_manager.remove_client(client)
        if room:
            self._broadcast_room(
                room,
                {
                    "type": MSG_OPPONENT_LEFT,
                    "message": f"{client.username or 'Opponent'} left the room.",
                    **room.snapshot(),
                },
            )
