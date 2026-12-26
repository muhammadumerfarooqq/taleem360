"""Which registered textbook figure is on the photo? Average of the DINOv2 and CLIP scores."""
import json
import threading
from dataclasses import dataclass

import numpy as np
from PIL import Image

from ..config import DATA_DIR
from .embedder import MODELS, Embedder
from .photo import decode_photo

TIP = "Fit the whole diagram inside the box and hold the phone steady"
NO_MODEL_TIP = "We know this diagram, but its 3D model is not ready yet"


@dataclass(frozen=True)
class Figure:
    label: str
    title: str
    figure: str
    model_id: str | None  # None = no 3D model exists yet


def build_answer(figure: Figure, score: float, cutoff: float) -> dict:
    """The answer for the best match. Below the cutoff we never say what it might be."""
    confidence = round(min(1.0, max(0.0, score)), 4)
    if not score >= cutoff:
        return {"status": "not_found", "reason": "low_confidence", "tip": TIP, "confidence": confidence}
    known = {"label": figure.title, "confidence": confidence, "matchedBy": "embedding", "figure": figure.figure}
    if figure.model_id is None:
        return {"status": "no_model", **known, "tip": NO_MODEL_TIP}
    return {"status": "ok", "modelId": figure.model_id, **known}


class Recognizer:
    def __init__(self):
        meta = json.loads((DATA_DIR / "figures.json").read_text(encoding="utf-8"))
        if meta["models"] != {m: [v["id"], v["revision"]] for m, v in MODELS.items()}:
            raise RuntimeError("The index was made with other AI models. Run scripts/build_index.py again.")
        self.figures = [Figure(f["label"], f["title"], f["figure"], f["modelId"]) for f in meta["figures"]]
        with np.load(DATA_DIR / "index.npz", allow_pickle=False) as index:
            self._refs = {m: index[m] for m in MODELS}
        if any(len(v) != len(self.figures) for v in self._refs.values()):
            raise RuntimeError("The index files do not belong together. Run scripts/build_index.py again.")
        cutoffs = json.loads((DATA_DIR / "threshold.json").read_text(encoding="utf-8"))["cutoffs"]
        self.cutoff = float(cutoffs["Average"]["B"])
        self._embedder = Embedder()
        self._lock = threading.Lock()  # one photo at a time keeps memory use flat

    def scores(self, im: Image.Image) -> np.ndarray:
        v = self._embedder.embed(im)
        return sum(self._refs[m] @ v[m] for m in MODELS) / len(MODELS)

    def recognize(self, data: bytes) -> dict:
        with self._lock:
            scores = self.scores(decode_photo(data))
        best = int(np.argmax(scores))
        return build_answer(self.figures[best], float(scores[best]), self.cutoff)
