"""API tests. All pictures are generated here; no textbook image is needed."""
import struct
import tempfile
import zlib
from io import BytesIO

import numpy as np
import pytest
from PIL import Image

from app.config import HOST, MAX_PHOTO_BYTES
from app.services.recognizer import Figure, build_answer

URL = "/api/v1/recognize"


def encode(im, fmt="JPEG", **options):
    out = BytesIO()
    im.save(out, fmt, **options)
    return out.getvalue()


def noise(w, h):
    return Image.fromarray(np.random.default_rng(1).integers(0, 256, (h, w, 3), dtype=np.uint8))


def send(client, data, name="photo.jpg", kind="image/jpeg", field="photo"):
    return client.post(URL, files={field: (name, data, kind)})


def assert_error(res, status, code):
    assert res.status_code == status
    body = res.json()
    assert set(body) == {"error"} and set(body["error"]) == {"code", "message"}
    assert body["error"]["code"] == code
    for leak in ("Traceback", "\\", ".py", "site-packages", "Error("):
        assert leak not in body["error"]["message"]


def test_health(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "version": "0.1.0"}


def test_listens_on_this_laptop_only():
    assert HOST == "127.0.0.1"


# ---------- photos that must be refused ----------


def test_text_file_with_a_jpg_name(client):
    assert_error(send(client, b"this is not a picture"), 400, "invalid_image")


@pytest.mark.parametrize("fmt", ["GIF", "BMP", "WEBP", "TIFF"])
def test_other_picture_types_even_if_called_jpeg(client, fmt):
    assert_error(send(client, encode(Image.new("RGB", (64, 64), "red"), fmt)), 400, "invalid_image")


def test_empty_photo(client):
    assert_error(send(client, b""), 400, "invalid_image")


def test_missing_photo_field(client):
    good = encode(Image.new("RGB", (64, 64)))
    assert_error(send(client, good, field="file"), 400, "invalid_image")


def test_photo_sent_as_text_field(client):
    assert_error(client.post(URL, data={"photo": "hello"}, files={"x": ("x", b"x")}), 400, "invalid_image")


def test_body_is_not_a_form(client):
    assert_error(client.post(URL, json={"photo": "x"}), 400, "invalid_request")
    assert_error(client.post(URL, content=b"junk", headers={"content-type": "multipart/form-data"}), 400, "invalid_request")


@pytest.mark.parametrize("fmt", ["JPEG", "PNG"])
def test_broken_image(client, fmt):
    whole = encode(noise(300, 300), fmt)
    assert_error(send(client, whole[: len(whole) // 2]), 400, "invalid_image")


@pytest.mark.parametrize("size", [MAX_PHOTO_BYTES + 1, MAX_PHOTO_BYTES + 200_000, 12 * 1024 * 1024, 30 * 1024 * 1024])
def test_too_large_file(client, size):
    jpeg = encode(Image.new("RGB", (64, 64)))
    assert_error(send(client, jpeg + b"\0" * (size - len(jpeg))), 413, "too_large")


@pytest.mark.parametrize("w,h", [(50_000, 50_000), (6001, 10), (5500, 5500)])
def test_too_many_pixels(client, w, h):
    # A tiny PNG file that only claims a huge size: refused from the header, before decoding.
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"\0" * 100)) + chunk(b"IEND", b"")
    assert_error(send(client, png, "x.png", "image/png"), 413, "too_large")


# ---------- photos that are fine but show no known figure ----------


@pytest.mark.parametrize("colour", ["white", "black", "grey"])
@pytest.mark.parametrize("fmt", ["JPEG", "PNG"])
def test_blank_image_is_not_found(client, colour, fmt):
    res = send(client, encode(Image.new("RGB", (640, 480), colour), fmt))
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "not_found" and body["reason"] == "low_confidence" and body["tip"]
    assert "label" not in body and "modelId" not in body


def test_random_noise_is_not_found(client):
    assert send(client, encode(noise(400, 300))).json()["status"] == "not_found"


@pytest.mark.parametrize("mode", ["L", "RGBA", "P", "CMYK"])
def test_other_colour_modes_do_not_crash(client, mode):
    fmt = "JPEG" if mode == "CMYK" else "PNG"
    assert send(client, encode(Image.new(mode, (50, 90)), fmt)).status_code == 200


def test_photo_is_never_written_to_disk(client, monkeypatch):
    def no_disk(*_, **__):
        raise AssertionError("a temporary file was created")

    monkeypatch.setattr(tempfile, "TemporaryFile", no_disk)
    monkeypatch.setattr(tempfile, "NamedTemporaryFile", no_disk)
    monkeypatch.setattr(tempfile.SpooledTemporaryFile, "rollover", no_disk)
    photo = encode(noise(1100, 1100), "PNG")
    assert 3_000_000 < len(photo) < MAX_PHOTO_BYTES  # well over the 1 MB where Starlette would use the disk
    assert send(client, photo, "x.png", "image/png").status_code == 200


# ---------- the answer rule ----------

GENERATOR = Figure("generator", "Electricity generator model", "Fig 11.4", "generator")
KIDNEY = Figure("kidney", "Kidney structure", "Fig 1.10", None)


def test_answer_with_a_3d_model():
    assert build_answer(GENERATOR, 0.9, 0.7) == {
        "status": "ok", "modelId": "generator", "label": "Electricity generator model",
        "confidence": 0.9, "matchedBy": "embedding", "figure": "Fig 11.4",
    }


def test_answer_without_a_3d_model_never_names_a_model():
    body = build_answer(KIDNEY, 0.9, 0.7)
    assert body["status"] == "no_model" and body["label"] == "Kidney structure" and body["figure"] == "Fig 1.10"
    assert "modelId" not in body


def test_below_the_cutoff_nothing_is_guessed():
    body = build_answer(GENERATOR, 0.6999, 0.7)
    assert body["status"] == "not_found"
    assert "Electricity" not in str(body) and "modelId" not in body
    assert build_answer(GENERATOR, 0.7, 0.7)["status"] == "ok"
    assert build_answer(GENERATOR, float("nan"), 0.7)["status"] == "not_found"


def test_index_has_10_figures_and_one_model(client):
    r = client.app.state.recognizer
    assert len(r.figures) == 10
    assert [f.model_id for f in r.figures if f.model_id] == ["generator"]
    assert r.cutoff == 0.7247  # the locked "Average, version B" cutoff


# ---------- who may call ----------


def test_cors_only_local_dev_addresses(client):
    ok = client.get("/api/v1/health", headers={"origin": "http://localhost:5173"})
    assert ok.headers["access-control-allow-origin"] == "http://localhost:5173"
    for origin in ("https://evil.example", "http://localhost:5173.evil.example", "null"):
        assert "access-control-allow-origin" not in client.get("/api/v1/health", headers={"origin": origin}).headers


def test_other_host_names_are_refused(client):
    assert client.get("/api/v1/health", headers={"host": "evil.example"}).status_code == 400


def test_unknown_address_and_method(client):
    assert_error(client.get("/api/v1/nothing"), 404, "not_found")
    assert_error(client.get("/docs"), 404, "not_found")
    assert_error(client.get(URL), 405, "invalid_request")


def test_unexpected_error_is_clean(client, monkeypatch, caplog):
    def boom(_):
        raise RuntimeError("secret C:\\path\\file.py")

    monkeypatch.setattr(client.app.state.recognizer, "recognize", boom)
    assert_error(send(client, encode(Image.new("RGB", (10, 10)))), 500, "server_error")
    assert "secret" not in caplog.text
