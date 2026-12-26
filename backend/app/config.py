"""Fixed settings of the recognition server. There are no secrets here and no .env file is read."""
from pathlib import Path

VERSION = "0.1.0"
API_PREFIX = "/api/v1"

# This laptop only. There is no login check yet, so the server must not be reachable from anywhere else.
HOST = "127.0.0.1"
PORT = 8000
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

# The Vite dev and preview addresses (http, and https from `npm run dev:https`).
ALLOWED_ORIGINS = [
    f"{scheme}://{host}:{port}"
    for scheme in ("http", "https")
    for host in ("localhost", "127.0.0.1")
    for port in (5173, 4173)
]

BACKEND_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = Path(__file__).resolve().parent / "data"
MODEL_CACHE = BACKEND_DIR / "venv" / "hf_cache"  # never committed

# Photo limits
MAX_PHOTO_BYTES = 5 * 1024 * 1024
MAX_BODY_BYTES = MAX_PHOTO_BYTES + 64 * 1024  # the photo plus the form around it
MAX_DISCARD_BYTES = 4 * MAX_PHOTO_BYTES  # read and throw away up to this much, so the client gets a clean 413
MAX_SIDE = 6000  # pixels; the photo is padded to a square, so the side is what costs memory
MAX_PIXELS = 25_000_000
