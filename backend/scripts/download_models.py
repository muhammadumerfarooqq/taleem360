"""Download the two AI models once (about 700 MB) into backend/venv/hf_cache. No account or key needed."""
import os
import sys
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "0"  # must be set before the import below
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.embedder import Embedder  # noqa: E402

Embedder()
print("Both models are ready.")
