import os
import sys

from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.dirname(BASE_DIR)
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

load_dotenv(os.path.join(BASE_DIR, ".env"), override=False)

DEFAULT_HOST = os.getenv("DEFAULT_HOST", "127.0.0.1")
DEFAULT_PORT = int(os.getenv("DEFAULT_PORT", "5050"))
