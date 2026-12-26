"""Turn a picture into numbers. Same steps as research/recognition-test/recognition_test.ipynb."""
import os

from ..config import MODEL_CACHE

os.environ["HF_HOME"] = str(MODEL_CACHE)
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
# The server never goes online: only scripts/download_models.py switches this off.
os.environ.setdefault("HF_HUB_OFFLINE", "1")

import numpy as np  # noqa: E402
import torch  # noqa: E402
from PIL import Image  # noqa: E402
from transformers import AutoModel, CLIPVisionModelWithProjection  # noqa: E402
from transformers.utils import logging as hf_logging  # noqa: E402

hf_logging.set_verbosity_error()
hf_logging.disable_progress_bar()

SIZE = 224

# Fixed versions (commit ids), so the model files cannot change under us. mean/std come from each
# model's own preprocessor_config.json.
MODELS = {
    "DINOv2": {
        "id": "facebook/dinov2-small",
        "revision": "ed25f3a31f01632728cabb09d1542f84ab7b0056",
        "mean": (0.485, 0.456, 0.406),
        "std": (0.229, 0.224, 0.225),
    },
    "CLIP": {
        "id": "openai/clip-vit-base-patch32",
        "revision": "3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268",
        "mean": (0.48145466, 0.4578275, 0.40821073),
        "std": (0.26862954, 0.26130258, 0.27577711),
    },
}


def pad_and_resize(im: Image.Image) -> Image.Image:
    """White borders to a square, then resize. Nothing is cut off."""
    side = max(im.size)
    square = Image.new("RGB", (side, side), "white")
    square.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    return square.resize((SIZE, SIZE), Image.Resampling.BICUBIC)


class Embedder:
    def __init__(self):
        d, c = MODELS["DINOv2"], MODELS["CLIP"]
        self._dino = AutoModel.from_pretrained(d["id"], revision=d["revision"]).eval()
        self._clip = CLIPVisionModelWithProjection.from_pretrained(c["id"], revision=c["revision"]).eval()
        self._mean = {m: torch.tensor(v["mean"]).view(3, 1, 1) for m, v in MODELS.items()}
        self._std = {m: torch.tensor(v["std"]).view(3, 1, 1) for m, v in MODELS.items()}

    @torch.inference_mode()
    def embed(self, im: Image.Image) -> dict[str, np.ndarray]:
        """One vector of length 1 per model."""
        pixels = torch.from_numpy(np.array(pad_and_resize(im))).permute(2, 0, 1).float() / 255
        out = {}
        for m in MODELS:
            x = ((pixels - self._mean[m]) / self._std[m]).unsqueeze(0)
            if m == "DINOv2":
                v = self._dino(pixel_values=x).last_hidden_state[0, 0]
            else:
                v = self._clip(pixel_values=x).image_embeds[0]
            out[m] = (v / v.norm()).numpy()
        return out
