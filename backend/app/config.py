"""Fixed settings of the recognition server. The Supabase settings are read from backend/.env in services/auth.py."""
from pathlib import Path

VERSION = "0.1.0"
API_PREFIX = "/api/v1"

# This laptop only. A phone reaches it through the Vite dev server (see app/vite.config.ts).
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
ENV_FILE = BACKEND_DIR / ".env"  # never committed
DATA_DIR = Path(__file__).resolve().parent / "data"
MODEL_CACHE = BACKEND_DIR / "venv" / "hf_cache"  # never committed

# Photo limits
PHOTOS_PER_MINUTE = 20  # per signed-in person
MAX_PHOTO_BYTES = 5 * 1024 * 1024
MAX_BODY_BYTES = MAX_PHOTO_BYTES + 64 * 1024  # the photo plus the form around it
MAX_DISCARD_BYTES = 4 * MAX_PHOTO_BYTES  # read and throw away up to this much, so the client gets a clean 413
MAX_SIDE = 6000  # pixels; the photo is padded to a square, so the side is what costs memory
MAX_PIXELS = 25_000_000
