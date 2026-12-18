# Online Multiplayer Sudoku Game (Desktop Client-Server)

A 2-player online Sudoku game built with Python, Tkinter (Client UI with a clean pink theme), TCP Sockets using length-prefixed JSON framing, multi-threaded server handling, and SQLite persistence.

## Architecture
- **Shared (`Code/Shared/`)**: Message constants and length-prefixed TCP JSON framing (`protocol.py`).
- **Server (`Code/Server/`)**: Multi-threaded TCP server, room management, Sudoku generator/validator, logging, SQLite database, and automated tests.
- **Client (`Code/Client/`)**: Tkinter desktop client with `HomeFrame`, `LobbyFrame`, `GameFrame`, and `ResultFrame`.

## How to Run

### 1. Start the Server
```bash
cd Code/Server
python main.py
```
Default host/port: `0.0.0.0:5050` (configurable via `.env` or environment variables).

### 2. Start Clients (run in 2 separate terminals)
```bash
cd Code/Client
python main.py
```
1. Enter your name and click **Connect** (default `127.0.0.1:5050`).
2. Player 1 clicks **Create Room** and shares the 4-digit room code.
3. Player 2 enters the room code and clicks **Join Room**.
4. Both players click **Ready** to start the match!

### 3. Run Server Tests
```bash
cd Code/Server
python -m unittest discover -s tests
```
