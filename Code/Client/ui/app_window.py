import tkinter as tk
from Shared.constants import THEME
from config import DEFAULT_HOST, DEFAULT_PORT
from network_client import NetworkClient
from ui.home_frame import HomeFrame
from ui.lobby_frame import LobbyFrame
from ui.game_frame import GameFrame
from ui.result_frame import ResultFrame


class AppWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sudoku 2P")
        self.geometry("620x740")
        self.minsize(560, 680)
        self.configure(bg=THEME["bg_main"])

        self.net = NetworkClient()
        self.state = {
            "host": DEFAULT_HOST,
            "port": DEFAULT_PORT,
            "username": "",
            "room_code": "",
            "difficulty": "Easy",
            "players": [],
            "ready": [],
            "turn": None,
            "puzzle": [],
            "board": [],
            "wrong_cells": set(),
            "scores": {},
            "mistakes": {},
            "winner": None,
            "duration_sec": 0,
            "elapsed_seconds": 0,
        }

        container = tk.Frame(self, bg=THEME["bg_main"])
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for name, FrameClass in {
            "home": HomeFrame,
            "lobby": LobbyFrame,
            "game": GameFrame,
            "result": ResultFrame,
        }.items():
            frame = FrameClass(parent=container, app=self)
            self.frames[name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("home")
        self.after(50, self._poll_network)

    def send_msg(self, payload: dict):
        self.net.send(payload)

    def show_frame(self, name: str):
        frame = self.frames[name]
        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()

    def _poll_network(self):
        while not self.net.incoming.empty():
            msg = self.net.incoming.get_nowait()
            for frame in self.frames.values():
                if hasattr(frame, "on_net_message"):
                    frame.on_net_message(msg)
        self.after(50, self._poll_network)
