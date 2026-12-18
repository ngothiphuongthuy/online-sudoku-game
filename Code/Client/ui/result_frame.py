import tkinter as tk
from Shared.constants import THEME


class ResultFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=THEME["bg_main"])
        self.app = app

        center = tk.Frame(self, bg=THEME["bg_main"])
        center.place(relx=0.5, rely=0.48, anchor="center")

        self.title_lbl = tk.Label(
            center,
            text="Match Finished",
            font=("Helvetica", 28, "bold"),
            bg=THEME["bg_main"],
            fg=THEME["text_title"],
        )
        self.title_lbl.pack(pady=(0, 16))

        self.detail_lbl = tk.Label(
            center,
            text="",
            font=("Helvetica", 13),
            bg=THEME["bg_main"],
            fg=THEME["text_main"],
            justify="center",
        )
        self.detail_lbl.pack(pady=(0, 26))

        btn_row = tk.Frame(center, bg=THEME["bg_main"])
        btn_row.pack()

        tk.Button(
            btn_row,
            text="Back to Lobby",
            font=("Helvetica", 12, "bold"),
            bg=THEME["btn_primary"],
            fg="#FFFFFF",
            activebackground=THEME["btn_primary_hover"],
            relief="flat",
            padx=22,
            pady=10,
            cursor="hand2",
            command=lambda: self.app.show_frame("lobby"),
        ).pack(side="left", padx=6)

        tk.Button(
            btn_row,
            text="Home",
            font=("Helvetica", 12, "bold"),
            bg=THEME["btn_secondary"],
            fg=THEME["text_title"],
            activebackground=THEME["btn_secondary_hover"],
            relief="flat",
            padx=22,
            pady=10,
            cursor="hand2",
            command=lambda: self.app.show_frame("home"),
        ).pack(side="left", padx=6)

    def on_show(self):
        st = self.app.state
        dur = st.get("duration_sec", 0)
        lines = [
            f"Winner: {st.get('winner') or 'N/A'}",
            f"Time: {dur // 60:02d}:{dur % 60:02d}",
            "",
        ]
        for p in st.get("players", []):
            sc = st.get("scores", {}).get(p, 0)
            mk = st.get("mistakes", {}).get(p, 0)
            lines.append(f"{p}: {sc} pts  |  {mk} mistakes")
        self.detail_lbl.config(text="".join(lines))
