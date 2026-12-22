# Online Multiplayer Sudoku Game (Desktop Client-Server)

A 2-player online Sudoku game built with Python, Tkinter (Client UI with a clean pink theme), TCP Sockets using length-prefixed JSON framing, multi-threaded server handling, and SQLite persistence.

## Architecture
- **Shared (`Code/Shared/`)**: Message constants and length-prefixed TCP JSON framing (`protocol.py`).
- **Server (`Code/Server/`)**: Multi-threaded TCP server, room management, Sudoku generator/validator, logging, SQLite database, and automated tests.
- **Client (`Code/Client/`)**: Tkinter desktop client with `HomeFrame`, `LobbyFrame`, `GameFrame`, and `ResultFrame`.

## How to Run

Start each terminal in the project root. Use the same Python version across
development machines, with Tkinter installed.

### 1. Create the Development Environment (once)

```bash
python -m venv .venv
source .venv/bin/activate
# For Windows:
.\.venv\Scripts\activate
python -m pip install -r Code\Server\requirements.txt -r Code\Client\requirements.txt

python -m pip install -r Code/Server/requirements.txt -r Code/Client/requirements.txt

cp Code/Server/.env.example Code/Server/.env
cp Code/Client/.env.example Code/Client/.env
```

On Windows, use `py -m venv .venv` to create the environment and
`.\.venv\Scripts\Activate.ps1` in PowerShell instead of `source .venv/bin/activate`.
The `.venv` directory is already ignored by Git. Run `deactivate` to leave it.

Edit `Code/Server/.env` to configure `SERVER_HOST`, `SERVER_PORT`, `DB_PATH`, and
`LOG_LEVEL`. In `Code/Client/.env`, set `DEFAULT_HOST` to the server's reachable
IP address (`127.0.0.1` for the same machine) and `DEFAULT_PORT` to `SERVER_PORT`.
Copy the examples only during first setup to preserve your settings.
Each app loads its own `.env` automatically, even when launched from another
directory. Existing environment variables take precedence over `.env`; missing
settings use the code defaults.

### 2. Start the Server

```bash
source .venv/bin/activate
cd Code/Server
python main.py
```
Default host/port: `0.0.0.0:5050` (configurable via `.env` or environment variables).

### 3. Start Clients (run in 2 separate terminals)

```bash
source .venv/bin/activate
cd Code/Client
python main.py
```

1. Enter your name and click **Connect** (default `127.0.0.1:5050`).
2. Player 1 clicks **Create Room** and shares the 4-digit room code.
3. Player 2 enters the room code and clicks **Join Room**.
4. Both players click **Ready** to start the match!

### 4. Run Server Tests

```bash
source .venv/bin/activate
cd Code/Server
python -m unittest discover -s tests
```
