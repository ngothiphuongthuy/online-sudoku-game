import sqlite3
import threading
import time
from config import DB_PATH


class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.lock = threading.Lock()
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def _init_db(self):
        with self.lock, self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    wins INTEGER DEFAULT 0,
                    games INTEGER DEFAULT 0
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS matches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    room_code TEXT NOT NULL,
                    player1 TEXT NOT NULL,
                    player2 TEXT NOT NULL,
                    winner TEXT,
                    difficulty TEXT NOT NULL,
                    duration_sec INTEGER NOT NULL,
                    created_at REAL NOT NULL
                )
                """
            )
            conn.commit()

    def register_user(self, username: str):
        with self.lock, self._connect() as conn:
            conn.execute("INSERT OR IGNORE INTO users (username) VALUES (?)", (username,))
            conn.commit()

    def record_match(self, room_code, p1, p2, winner, difficulty, duration_sec):
        with self.lock, self._connect() as conn:
            for u in (p1, p2):
                if u:
                    is_win = 1 if u == winner else 0
                    conn.execute(
                        "UPDATE users SET games = games + 1, wins = wins + ? WHERE username = ?",
                        (is_win, u),
                    )
            conn.execute(
                """
                INSERT INTO matches (room_code, player1, player2, winner, difficulty, duration_sec, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (room_code, p1, p2, winner, difficulty, duration_sec, time.time()),
            )
            conn.commit()
