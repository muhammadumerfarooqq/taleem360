"""SETUP ONLY - NOT A RESULT. Compare the running server with the research notebook.

Sends the 15 screen photos, cropped with crops.csv, to the server and compares the scores with the
notebook's "Average, version B". Start the server first. Needs the local (never committed) photos.
Exit code 0 = everything agrees.
"""
import csv
import sys
import time
from io import BytesIO
from pathlib import Path

import httpx
from PIL import Image, ImageOps

TAG = "SETUP ONLY - NOT A RESULT"
URL = "http://127.0.0.1:8000/api/v1/recognize"
MAX_DIFFERENCE = 0.005
RESEARCH = Path(__file__).resolve().parents[2] / "research" / "recognition-test"
PHOTOS = RESEARCH / "data" / "photos_screen"


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


notebook = {
    r["photo"]: r for r in rows(RESEARCH / "results" / "screen_all_scores.csv")
    if r["method"] == "Average" and r["version"] == "B"
}
titles = {Path(r["file"]).stem: r["title"] for r in rows(RESEARCH / "data" / "reference" / "labels.csv")}
cutoff = 0.7247


def ask(client, data, name, kind):
    t = time.perf_counter()
    res = client.post(URL, files={"photo": (name, data, kind)})
    seconds = time.perf_counter() - t
    res.raise_for_status()
    return res.json(), seconds


def like_the_app(crop):
    """What api.ts will send: longest side 1024, JPEG quality 85."""
    im = crop.copy()
    im.thumbnail((1024, 1024))
    out = BytesIO()
    im.save(out, "JPEG", quality=85)
    return out.getvalue()


problems, times, differences = [], [], []
print(TAG)
print(f"{'photo':15}{'server answer':44}{'server':>8}{'notebook':>10}{'diff':>8}{'as app JPEG':>13}")
with httpx.Client(timeout=30) as client:
    for box in rows(PHOTOS / "crops.csv"):
        name = box["file"]
        with Image.open(PHOTOS / name) as im:
            crop = ImageOps.exif_transpose(im).convert("RGB").crop([int(box[k]) for k in ("x1", "y1", "x2", "y2")])
        png = BytesIO()
        crop.save(png, "PNG")
        got, _ = ask(client, png.getvalue(), "photo.png", "image/png")
        app, seconds = ask(client, like_the_app(crop), "photo.jpg", "image/jpeg")
        times.append(seconds)

        expected = notebook[name]
        score = float(expected["score_1"])
        differences.append(abs(got["confidence"] - score))
        want = titles[expected["guess_1"]] if score >= cutoff else None
        for kind, answer in (("PNG", got), ("app JPEG", app)):
            if answer.get("label") != want:
                problems.append(f"{name} ({kind}): answer {answer.get('label')}, notebook {want}")
            if name != "08_a.jpg" and "modelId" in answer:
                problems.append(f"{name} ({kind}): came back as a 3D model: {answer['modelId']}")
        if differences[-1] > MAX_DIFFERENCE:
            problems.append(f"{name}: score differs by {differences[-1]:.4f}")
        text = got["status"] + (f": {got['label']}" if "label" in got else "")
        print(f"{name:15}{text:44}{got['confidence']:8.4f}{score:10.4f}{differences[-1]:8.4f}{app['confidence']:13.4f}")

print(f"\nPhotos: {len(times)}. Largest score difference: {max(differences):.4f} (allowed {MAX_DIFFERENCE})")
print(f"Average time per photo (JPEG, request to answer): {sum(times) / len(times):.3f} s, slowest {max(times):.3f} s")
print("Bicycle dynamo came back as the generator:", "YES" if any(p.startswith("09_a") for p in problems) else "no")
print("PROBLEMS:\n  " + "\n  ".join(problems) if problems else "All 15 agree with the notebook.")
print(TAG)
sys.exit(1 if problems else 0)
