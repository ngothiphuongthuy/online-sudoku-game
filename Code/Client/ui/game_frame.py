import tkinter as tk
from Shared.constants import (
    MSG_BOARD_UPDATE,
    MSG_GAME_OVER,
    MSG_MOVE,
    MSG_MOVE_REJECTED,
    MSG_OPPONENT_LEFT,
    THEME,
)


class GameFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=THEME["bg_main"])
        self.app = app
        self.selected = (0, 0)
        self.cells = [[None for _ in range(9)] for _ in range(9)]
        self.timer_job = None

        top = tk.Frame(self, bg=THEME["bg_main"])
        top.pack(fill="x", padx=20, pady=(12, 4))

        self.turn_lbl = tk.Label(
            top,
            text="Turn: ...",
            font=("Helvetica", 13, "bold"),
            bg=THEME["bg_main"],
            fg=THEME["text_title"],
        )
        self.turn_lbl.pack(side="left")

        self.timer_lbl = tk.Label(
            top,
            text="00:00",
            font=("Helvetica", 13, "bold"),
            bg=THEME["bg_main"],
            fg=THEME["text_muted"],
        )
        self.timer_lbl.pack(side="right")

        self.score_lbl = tk.Label(
            self,
            text="",
            font=("Helvetica", 11, "bold"),
            bg=THEME["bg_main"],
            fg=THEME["text_main"],
        )
        self.score_lbl.pack(pady=(0, 4))

        self.status_lbl = tk.Label(
            self,
            text="",
            font=("Helvetica", 10),
            bg=THEME["bg_main"],
            fg=THEME["text_muted"],
        )
        self.status_lbl.pack(pady=(0, 8))

        wrapper = tk.Frame(self, bg=THEME["border"], padx=3, pady=3)
        wrapper.pack()

        for br in range(3):
            for bc in range(3):
                block = tk.Frame(wrapper, bg=THEME["border"], padx=2, pady=2)
                block.grid(row=br, column=bc, padx=1, pady=1)
                for ir in range(3):
                    for ic in range(3):
                        r = br * 3 + ir
                        c = bc * 3 + ic
                        lbl = tk.Label(
                            block,
                            text="",
                            width=3,
                            height=1,
                            font=("Helvetica", 20, "bold"),
                            bg=THEME["bg_card"],
                            fg=THEME["text_main"],
                            relief="ridge",
                            bd=1,
                            cursor="hand2",
                        )
                        lbl.grid(row=ir, column=ic, padx=1, pady=1, ipadx=4, ipady=4)
                        lbl.bind("<Button-1>", lambda e, row=r, col=c: self.select_cell(row, col))
                        self.cells[r][c] = lbl

        keypad = tk.Frame(self, bg=THEME["bg_main"])
        keypad.pack(pady=(14, 12))

        for n in range(1, 10):
            tk.Button(
                keypad,
                text=str(n),
                font=("Helvetica", 12, "bold"),
                width=3,
                bg=THEME["btn_secondary"],
                fg=THEME["text_title"],
                activebackground=THEME["btn_secondary_hover"],
                relief="flat",
                cursor="hand2",
                command=lambda val=n: self.send_move(val),
            ).pack(side="left", padx=3)

        tk.Button(
            keypad,
            text="Clear",
            font=("Helvetica", 11, "bold"),
            bg="#FEE2E2",
            fg="#991B1B",
            relief="raised",
            padx=8,
            cursor="hand2",
            command=lambda: self.send_move(0),
        ).pack(side="left", padx=(8, 0))

        self.bind_all("<Key>", self._on_key)

    def on_show(self):
        self._update_info()
        self.render_board()
        self._start_timer()

    def _start_timer(self):
        self._stop_timer()
        self._tick()

    def _stop_timer(self):
        if self.timer_job:
            self.after_cancel(self.timer_job)
            self.timer_job = None

    def _tick(self):
        s = self.app.state["elapsed_seconds"]
        self.timer_lbl.config(text=f"{s // 60:02d}:{s % 60:02d}")
        self.app.state["elapsed_seconds"] += 1
        self.timer_job = self.after(1000, self._tick)

    def _update_info(self):
        st = self.app.state
        turn = st["turn"]
        me = st["username"]
        if turn == me:
            self.turn_lbl.config(text=f"Your Turn ({me})", fg=THEME["success"])
        else:
            self.turn_lbl.config(text=f"Turn: {turn}", fg=THEME["text_muted"])

        parts = []
        for p in st["players"]:
            sc = st["scores"].get(p, 0)
            mk = st["mistakes"].get(p, 0)
            parts.append(f"{p}: {sc} pts ({mk} mistakes)")
        self.score_lbl.config(text="   |   ".join(parts))

    def select_cell(self, r, c):
        self.selected = (r, c)
        self.render_board()

    def _on_key(self, event):
        if not self.winfo_ismapped():
            return
        r, c = self.selected
        if event.char and event.char in "123456789":
            self.send_move(int(event.char))
        elif event.keysym in ("BackSpace", "Delete", "0"):
            self.send_move(0)
        elif event.keysym == "Up":
            self.select_cell((r - 1) % 9, c)
        elif event.keysym == "Down":
            self.select_cell((r + 1) % 9, c)
        elif event.keysym == "Left":
            self.select_cell(r, (c - 1) % 9)
        elif event.keysym == "Right":
            self.select_cell(r, (c + 1) % 9)

    def send_move(self, val: int):
        if self.app.state["turn"] != self.app.state["username"]:
            self.status_lbl.config(text="It is not your turn yet!", fg=THEME["error"])
            return
        r, c = self.selected
        self.app.send_msg({"type": MSG_MOVE, "row": r, "col": c, "val": val})

    def render_board(self):
        st = self.app.state
        board = st["board"]
        puzzle = st["puzzle"]
        wrong_cells = st["wrong_cells"]
        sr, sc = self.selected

        if not board:
            return

        for r in range(9):
            for c in range(9):
                val = board[r][c]
                fixed = puzzle[r][c] != 0
                is_sel = (r, c) == (sr, sc)
                same_unit = (r == sr or c == sc or (r // 3 == sr // 3 and c // 3 == sc // 3))

                if is_sel:
                    bg = THEME["bg_selected"]
                elif same_unit:
                    bg = THEME["bg_unit"]
                elif fixed:
                    bg = THEME["bg_fixed"]
                else:
                    bg = THEME["bg_card"]

                if fixed:
                    fg = THEME["text_main"]
                elif (r, c) in wrong_cells:
                    fg = THEME["error"]
                else:
                    fg = THEME["text_player"]

                self.cells[r][c].config(text=str(val) if val != 0 else "", bg=bg, fg=fg)

    def on_net_message(self, msg: dict):
        mtype = msg.get("type")
        if mtype == MSG_BOARD_UPDATE:
            r, c = msg["row"], msg["col"]
            self.app.state["board"] = msg["board"]
            self.app.state["turn"] = msg["turn"]
            self.app.state["scores"] = msg.get("scores", {})
            self.app.state["mistakes"] = msg.get("mistakes", {})
            if msg.get("wrong"):
                self.app.state["wrong_cells"].add((r, c))
                self.status_lbl.config(text=f"{msg.get('by')} made a mistake at ({r+1}, {c+1})!", fg=THEME["error"])
            else:
                self.app.state["wrong_cells"].discard((r, c))
                self.status_lbl.config(text=f"{msg.get('by')} updated ({r+1}, {c+1})", fg=THEME["success"])
            self._update_info()
            self.render_board()
        elif mtype == MSG_MOVE_REJECTED:
            self.status_lbl.config(text=msg.get("reason", "Invalid move"), fg=THEME["error"])
        elif mtype == MSG_GAME_OVER:
            self._stop_timer()
            self.app.state["winner"] = msg.get("winner")
            self.app.state["scores"] = msg.get("scores", {})
            self.app.state["mistakes"] = msg.get("mistakes", {})
            self.app.state["duration_sec"] = msg.get("duration_sec", self.app.state["elapsed_seconds"])
            self.app.show_frame("result")
        elif mtype == MSG_OPPONENT_LEFT:
            self._stop_timer()
            self.app.state["room_code"] = msg.get("room_code", "")
            self.app.state["players"] = msg.get("players", [])
            self.app.state["ready"] = msg.get("ready", [])
            self.app.show_frame("lobby")
