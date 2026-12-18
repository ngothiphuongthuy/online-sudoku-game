DEFAULT_HOST = "127.0.0.1"
SERVER_BIND_HOST = "0.0.0.0"
DEFAULT_PORT = 5050

DIFFICULTY_REMOVALS = {
    "Easy": 36,
    "Medium": 46,
    "Hard": 54,
}

# Message types
MSG_LOGIN = "login"
MSG_LOGIN_OK = "login_ok"
MSG_CREATE_ROOM = "create_room"
MSG_JOIN_ROOM = "join_room"
MSG_SET_DIFFICULTY = "set_difficulty"
MSG_READY = "ready"
MSG_MOVE = "move"
MSG_ROOM_JOINED = "room_joined"
MSG_ROOM_UPDATE = "room_update"
MSG_GAME_START = "game_start"
MSG_BOARD_UPDATE = "board_update"
MSG_MOVE_REJECTED = "move_rejected"
MSG_GAME_OVER = "game_over"
MSG_OPPONENT_LEFT = "opponent_left"
MSG_ERROR = "error"
MSG_DISCONNECTED = "disconnected"

# Pink UI Palette
THEME = {
    "bg_main": "#FFF5F7",
    "bg_card": "#FFFFFF",
    "bg_fixed": "#FCE7F3",
    "bg_unit": "#FBCFE8",
    "bg_selected": "#F9A8D4",
    "border": "#DB2777",
    "btn_primary": "#EC4899",
    "btn_primary_hover": "#DB2777",
    "btn_secondary": "#FBCFE8",
    "btn_secondary_hover": "#F9A8D4",
    "text_main": "#4A0D27",
    "text_title": "#831843",
    "text_muted": "#9D174D",
    "text_player": "#BE185D",
    "error": "#DC2626",
    "success": "#16A34A",
}
