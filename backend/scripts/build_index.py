"""Turn the 10 reference pictures into numbers for the server. Run again only when the references change.

Reads   research/recognition-test/data/reference/ (local only, never committed)
Writes  backend/app/data/: index.npz (embeddings), figures.json (labels), threshold.json (copied unchanged)
No picture is copied, so these files can be committed.
"""
import csv
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
from app.config import DATA_DIR  # noqa: E402
from app.services.embedder import MODELS, Embedder  # noqa: E402

RESEARCH = BACKEND.parent / "research" / "recognition-test"
REFERENCES = RESEARCH / "data" / "reference"

# Figures that have a 3D model in the app today: label in labels.csv -> model id in the app.
MODEL_IDS = {"generator": "generator"}

with open(REFERENCES / "labels.csv", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
assert set(MODEL_IDS) <= {r["label"] for r in rows}

embedder = Embedder()
vectors = {m: [] for m in MODELS}
for r in rows:
    with Image.open(REFERENCES / r["file"]) as im:
        v = embedder.embed(ImageOps.exif_transpose(im).convert("RGB"))
    for m in MODELS:
        vectors[m].append(v[m])
vectors = {m: np.stack(v).astype(np.float32) for m, v in vectors.items()}

# Every reference must match itself best.
average = sum(v @ v.T for v in vectors.values()) / len(vectors)
correct = int((average.argmax(axis=1) == np.arange(len(rows))).sum())
print(f"Sanity check: {correct}/{len(rows)} references match themselves")
if correct != len(rows):
    sys.exit("Stopped: nothing was written.")

DATA_DIR.mkdir(exist_ok=True)
np.savez(DATA_DIR / "index.npz", **vectors)
meta = {
    "models": {m: [v["id"], v["revision"]] for m, v in MODELS.items()},
    "figures": [
        {"label": r["label"], "title": r["title"], "figure": f"Fig {r['book_figure']}", "modelId": MODEL_IDS.get(r["label"])}
        for r in rows
    ],
}
(DATA_DIR / "figures.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
shutil.copyfile(RESEARCH / "results" / "threshold.json", DATA_DIR / "threshold.json")
print("Wrote index.npz, figures.json and threshold.json to backend/app/data/")
