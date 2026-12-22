import os
import sys

from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.dirname(BASE_DIR)
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

load_dotenv(os.path.join(BASE_DIR, ".env"), override=False)

SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", "5050"))
DB_PATH = os.getenv("DB_PATH", os.path.join(BASE_DIR, "sudoku.db"))
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
