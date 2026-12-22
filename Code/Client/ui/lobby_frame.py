import tkinter as tk
from Shared.constants import (
    MSG_CREATE_ROOM,
    MSG_ERROR,
    MSG_GAME_START,
    MSG_JOIN_ROOM,
    MSG_LOGIN,
    MSG_LOGIN_OK,
    MSG_OPPONENT_LEFT,
    MSG_READY,
    MSG_ROOM_JOINED,
    MSG_ROOM_UPDATE,
    MSG_SET_DIFFICULTY,
    THEME,
)


class LobbyFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=THEME["bg_main"])
        self.app = app
        self.diff_var = tk.StringVar(value=self.app.state["difficulty"])

        top = tk.Frame(self, bg=THEME["bg_main"])
        top.pack(fill="x", padx=20, pady=12)

        self._create_home_button(top).pack(side="left")

        box = tk.Frame(self, bg=THEME["bg_main"])
        box.pack(fill="both", expand=True, padx=28, pady=6)

        conn_row = tk.Frame(box, bg=THEME["bg_main"])
        conn_row.pack(fill="x", pady=(0, 12))

        tk.Label(conn_row, text="Host:", font=("Helvetica", 11, "bold"), bg=THEME["bg_main"], fg=THEME["text_main"]).pack(side="left")
        self.host_entry = tk.Entry(conn_row, width=14, font=("Helvetica", 11), bg=THEME["bg_card"], fg=THEME["text_main"])
        self.host_entry.insert(0, self.app.state["host"])
        self.host_entry.pack(side="left", padx=(4, 10))

        tk.Label(conn_row, text="Port:", font=("Helvetica", 11, "bold"), bg=THEME["bg_main"], fg=THEME["text_main"]).pack(side="left")
        self.port_entry = tk.Entry(conn_row, width=7, font=("Helvetica", 11), bg=THEME["bg_card"], fg=THEME["text_main"])
        self.port_entry.insert(0, str(self.app.state["port"]))
        self.port_entry.pack(side="left", padx=(4, 10))

        tk.Label(conn_row, text="Name:", font=("Helvetica", 11, "bold"), bg=THEME["bg_main"], fg=THEME["text_main"]).pack(side="left")
        self.name_entry = tk.Entry(conn_row, width=12, font=("Helvetica", 11), bg=THEME["bg_card"], fg=THEME["text_main"])
        self.name_entry.pack(side="left", padx=(4, 8))

        tk.Button(
            conn_row,
            text="Connect",
            font=("Helvetica", 10, "bold"),
            bg=THEME["btn_primary"],
            fg="#FFFFFF",
            activebackground=THEME["btn_primary_hover"],
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
            command=self.connect_and_login,
        ).pack(side="left")

        room_row = tk.Frame(box, bg=THEME["bg_main"])
        room_row.pack(fill="x", pady=(4, 12))

        tk.Button(
            room_row,
            text="Create Room",
            font=("Helvetica", 11, "bold"),
            bg=THEME["text_title"],
            fg="#FFFFFF",
            activebackground=THEME["btn_primary_hover"],
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.create_room,
        ).pack(side="left", padx=(0, 14))

        tk.Label(room_row, text="Room Code:", font=("Helvetica", 11), bg=THEME["bg_main"], fg=THEME["text_main"]).pack(side="left")
        self.code_entry = tk.Entry(room_row, width=8, font=("Helvetica", 11), bg=THEME["bg_card"], fg=THEME["text_main"])
        self.code_entry.pack(side="left", padx=(4, 8))

        tk.Button(
            room_row,
            text="Join Room",
            font=("Helvetica", 11, "bold"),
            bg=THEME["btn_secondary"],
            fg=THEME["text_title"],
            activebackground=THEME["btn_secondary_hover"],
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            command=self.join_room,
        ).pack(side="left")

        diff_row = tk.Frame(box, bg=THEME["bg_main"])
        diff_row.pack(fill="x", pady=(0, 12))
        tk.Label(diff_row, text="Difficulty:", font=("Helvetica", 11, "bold"), bg=THEME["bg_main"], fg=THEME["text_main"]).pack(side="left", padx=(0, 8))
        for d in ("Easy", "Medium", "Hard"):
            tk.Radiobutton(
                diff_row,
                text=d,
                variable=self.diff_var,
                value=d,
                font=("Helvetica", 11),
                bg=THEME["bg_main"],
                fg=THEME["text_main"],
                activebackground=THEME["bg_main"],
                selectcolor=THEME["bg_unit"],
                command=self.on_diff_change,
            ).pack(side="left", padx=6)

        self.room_info = tk.Label(
            box,
            text="Not in a room",
            font=("Helvetica", 12, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["text_main"],
            relief="solid",
            bd=1,
            anchor="w",
            justify="left",
            padx=14,
            pady=14,
        )
        self.room_info.pack(fill="x", pady=(4, 12))

        self.status_lbl = tk.Label(
            box,
            text="",
            font=("Helvetica", 10),
            bg=THEME["bg_main"],
            fg=THEME["error"],
        )
        self.status_lbl.pack(pady=(0, 10))

        self.ready_btn = tk.Button(
            box,
            text="Ready",
            font=("Helvetica", 13, "bold"),
            bg=THEME["btn_primary"],
            fg="#FFFFFF",
            activebackground=THEME["btn_primary_hover"],
            relief="flat",
            padx=28,
            pady=10,
            cursor="hand2",
            state="disabled",
            command=self.send_ready,
        )
        self.ready_btn.pack()

    def _create_home_button(self, parent):
        """Create a circular canvas button with a centered house icon."""
        size = 42
        canvas = tk.Canvas(
            parent,
            width=size,
            height=size,
            bg=THEME["bg_main"],
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        circle = canvas.create_oval(
            2,
            2,
            size - 2,
            size - 2,
            fill=THEME["btn_secondary"],
            outline=THEME["border"],
            width=1.5,
        )
        canvas.create_polygon(
            21, 10,
            10, 20,
            32, 20,
            fill=THEME["text_title"],
            outline=THEME["text_title"],
        )
        canvas.create_rectangle(
            14, 20, 28, 30,
            fill=THEME["text_title"],
            outline=THEME["text_title"],
        )
        door = canvas.create_rectangle(
            19, 24, 23, 30,
            fill=THEME["btn_secondary"],
            outline=THEME["btn_secondary"],
        )

        def set_bg(color):
            canvas.itemconfig(circle, fill=color)
            canvas.itemconfig(door, fill=color, outline=color)

        def on_release(event):
            in_bounds = 0 <= event.x <= size and 0 <= event.y <= size
            set_bg(THEME["btn_secondary_hover"] if in_bounds else THEME["btn_secondary"])
            if in_bounds:
                self.app.show_frame("home")

        canvas.bind("<Enter>", lambda _e: set_bg(THEME["btn_secondary_hover"]))
        canvas.bind("<Leave>", lambda _e: set_bg(THEME["btn_secondary"]))
        canvas.bind("<Button-1>", lambda _e: set_bg(THEME["bg_selected"]))
        canvas.bind("<ButtonRelease-1>", on_release)
        return canvas

    def connect_and_login(self):
        host = self.host_entry.get().strip() or "127.0.0.1"
        try:
            port = int(self.port_entry.get().strip() or "5050")
        except ValueError:
            self.status_lbl.config(text="Port must be a number.", fg=THEME["error"])
            return
        name = self.name_entry.get().strip()
        if not name:
            self.status_lbl.config(text="Enter a player name first.", fg=THEME["error"])
            return
        try:
            self.app.net.connect(host, port)
            self.app.state["host"] = host
            self.app.state["port"] = port
            self.app.state["username"] = name
            self.app.send_msg({"type": MSG_LOGIN, "username": name})
            self.status_lbl.config(text="Connecting...", fg=THEME["text_muted"])
        except OSError as exc:
            self.status_lbl.config(text=f"Connection failed: {exc}", fg=THEME["error"])

    def create_room(self):
        if not self.app.state["username"]:
            self.status_lbl.config(text="Connect and enter a name first.", fg=THEME["error"])
            return
        self.app.send_msg({"type": MSG_CREATE_ROOM, "difficulty": self.diff_var.get()})

    def join_room(self):
        code = self.code_entry.get().strip()
        if not self.app.state["username"] or not code:
            self.status_lbl.config(text="Enter a name and room code.", fg=THEME["error"])
            return
        self.app.send_msg({"type": MSG_JOIN_ROOM, "room_code": code})

    def on_diff_change(self):
        self.app.state["difficulty"] = self.diff_var.get()
        if self.app.state["room_code"]:
            self.app.send_msg({"type": MSG_SET_DIFFICULTY, "difficulty": self.diff_var.get()})

    def send_ready(self):
        self.app.send_msg({"type": MSG_READY})
        self.ready_btn.config(state="disabled", text="Ready...")

    def _refresh_room_box(self):
        st = self.app.state
        code = st["room_code"]
        if not code:
            self.room_info.config(text="Not in a room")
            self.ready_btn.config(state="disabled", text="Ready")
            return

        players = st["players"]
        ready = set(st["ready"])
        lines = [f"Room: {code}  |  Difficulty: {st['difficulty']}"]
        for i in range(2):
            if i < len(players):
                p = players[i]
                mark = " [READY]" if p in ready else " [Not Ready]"
                lines.append(f"Player {i + 1}: {p}{mark}")
            else:
                lines.append(f"Player {i + 1}: (Waiting...)")
        self.room_info.config(text="".join(lines))

        can_ready = len(players) == 2 and st["username"] not in ready
        self.ready_btn.config(state="normal" if can_ready else "disabled")

    def on_net_message(self, msg: dict):
        mtype = msg.get("type")
        if mtype == MSG_LOGIN_OK:
            self.status_lbl.config(text=f"Connected as: {msg['username']}", fg=THEME["success"])
        elif mtype in (MSG_ROOM_JOINED, MSG_ROOM_UPDATE, MSG_OPPONENT_LEFT):
            self.app.state["room_code"] = msg.get("room_code", "")
            self.app.state["difficulty"] = msg.get("difficulty", "Easy")
            self.diff_var.set(self.app.state["difficulty"])
            self.app.state["players"] = msg.get("players", [])
            self.app.state["ready"] = msg.get("ready", [])
            self._refresh_room_box()
            if mtype == MSG_OPPONENT_LEFT:
                self.status_lbl.config(text=msg.get("message", "Opponent left the room."), fg=THEME["error"])
        elif mtype == MSG_GAME_START:
            self.app.state["puzzle"] = msg["puzzle"]
            self.app.state["board"] = msg["board"]
            self.app.state["players"] = msg["players"]
            self.app.state["turn"] = msg["turn"]
            self.app.state["scores"] = msg.get("scores", {})
            self.app.state["mistakes"] = msg.get("mistakes", {})
            self.app.state["wrong_cells"] = set()
            self.app.state["elapsed_seconds"] = 0
            self.app.show_frame("game")
        elif mtype == MSG_ERROR:
            self.status_lbl.config(text=msg.get("message", "Error"), fg=THEME["error"])
