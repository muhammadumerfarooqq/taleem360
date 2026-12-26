"""Login check and rate limit. Every key and token is made here; nothing real is used."""
import asyncio
import base64
import json
import logging
import time
from io import BytesIO

import jwt
import pytest
from conftest import SHARED_SECRET
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient
from PIL import Image

from app.errors import ApiError
from app.main import app
from app.routers import recognize as route
from app.services import auth
from app.services.auth import LoginCheck, Settings, SetupError, load_settings
from app.services.rate_limit import RateLimit

URL = "/api/v1/recognize"


def photo():
    out = BytesIO()
    Image.new("RGB", (60, 40), "white").save(out, "JPEG")
    return out.getvalue()


def send(server, token=None, header=None, data=None):
    headers = {}
    if token or header:
        headers["Authorization"] = header or f"Bearer {token}"
    return server.post(URL, files={"photo": ("p.jpg", data or photo(), "image/jpeg")}, headers=headers)


def assert_refused(res):
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "unauthorized"


# ---------- tokens ----------


def test_valid_token(server, supabase):
    res = send(server, supabase.token())
    assert res.status_code == 200 and res.json()["status"] == "not_found"


def test_health_needs_no_token(server):
    assert server.get("/api/v1/health").status_code == 200


def test_no_token(server):
    assert_refused(send(server))


@pytest.mark.parametrize("header", ["Bearer", "Bearer ", "Bearer not-a-token", "Bearer a.b.c", "Basic abc", "Bearer " + "x" * 20_000])
def test_broken_token(server, header):
    assert_refused(send(server, header=header))


def test_token_with_changed_content(server, supabase):
    head, _, signature = supabase.token().split(".")
    body = base64.urlsafe_b64encode(json.dumps(supabase.claims()).encode()).rstrip(b"=").decode()
    assert_refused(send(server, f"{head}.{body}.{signature}"))


def test_expired_token(server, supabase):
    assert_refused(send(server, supabase.token(exp=int(time.time()) - 60)))


@pytest.mark.parametrize("change", [
    {"iss": "https://other-project.supabase.co/auth/v1"}, {"aud": "something-else"},
    {"role": "anon"}, {"role": "service_role"}, {"role": None},
    {"iss": None}, {"aud": None}, {"exp": None}, {"sub": None}, {"sub": ""},
])
def test_wrong_or_missing_claims(server, supabase, change):
    assert_refused(send(server, supabase.token(**change)))


def test_token_signed_with_another_key(server, supabase):
    other = ec.generate_private_key(ec.SECP256R1())
    assert_refused(send(server, supabase.token(key=other)))
    assert_refused(send(server, supabase.token(key=other, kid="unknown-key")))


def test_unsigned_token(server, supabase):
    assert_refused(send(server, jwt.encode(supabase.claims(), None, algorithm="none", headers={"kid": supabase.kid})))


def test_public_key_used_as_shared_secret(server, supabase):
    # The classic trick: sign with the PUBLIC key as if it were a password.
    public = supabase.key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    import hashlib
    import hmac

    part = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=")  # noqa: E731
    text = part({"alg": "HS256", "typ": "JWT", "kid": supabase.kid}) + b"." + part(supabase.claims())
    signature = base64.urlsafe_b64encode(hmac.new(public, text, hashlib.sha256).digest()).rstrip(b"=")
    assert_refused(send(server, (text + b"." + signature).decode()))


def test_login_is_checked_before_the_photo(server, supabase, monkeypatch):
    async def must_not_run(_):
        raise AssertionError("the photo was read")

    monkeypatch.setattr(route, "read_photo", must_not_run)
    assert_refused(send(server))
    assert_refused(send(server, data=b"x" * (6 * 1024 * 1024)))
    assert send(server, supabase.token()).status_code == 500  # proves the trap works


def test_nothing_private_is_logged(server, supabase, caplog):
    caplog.set_level(logging.DEBUG)
    good, bad = supabase.token(sub="private-user-id", email="private@example.com"), supabase.token(exp=1)
    send(server, good)
    send(server, bad)
    for secret in (good, bad, good.split(".")[1], "private-user-id", "private@example.com"):
        assert secret not in caplog.text


# ---------- key changes ----------


def run(coroutine):
    return asyncio.run(coroutine)


async def with_check(settings, work):
    check = LoginCheck(settings)
    try:
        await check.start()
        return await work(check)
    finally:
        await check.close()


def test_new_signing_key_is_found_without_asking_too_often(supabase, monkeypatch):
    new = ec.generate_private_key(ec.SECP256R1())

    async def work(check):
        monkeypatch.setattr(supabase, "keys", [*supabase.keys, supabase.public_jwk(new, "new-key")])
        token = f"Bearer {supabase.token(key=new, kid='new-key', sub='someone')}"
        calls = supabase.key_calls
        for _ in range(5):
            with pytest.raises(ApiError):
                await check.user_id(token)
        assert supabase.key_calls == calls  # just read, so not read again yet
        monkeypatch.setattr(auth, "KEYS_MIN_GAP", -1)
        assert await check.user_id(token) == "someone"

    run(with_check(Settings(supabase.url), work))


# ---------- older projects: shared secret, so Supabase is asked ----------


def hs256(supabase, secret=SHARED_SECRET, **changes):
    return "Bearer " + jwt.encode(supabase.claims(**changes), secret, algorithm="HS256")


def test_shared_secret_token_is_checked_by_supabase(supabase, monkeypatch):
    monkeypatch.setattr(supabase, "keys", [])

    async def work(check):
        assert await check.user_id(hs256(supabase, sub="someone")) == "someone"
        for bad in (hs256(supabase, secret="z" * 64), hs256(supabase, exp=1), hs256(supabase, iss="supabase"), hs256(supabase, role="anon")):
            with pytest.raises(ApiError) as e:
                await check.user_id(bad)
            assert e.value.status == 401
        monkeypatch.setattr(supabase, "broken", True)
        with pytest.raises(ApiError) as e:  # Supabase is down: refused, never let through
            await check.user_id(hs256(supabase))
        assert (e.value.status, e.value.code) == (500, "server_error")

    run(with_check(Settings(supabase.url, "public-anon-key"), work))


def test_shared_secret_token_without_anon_key_is_refused(server, supabase):
    calls = supabase.user_calls
    assert_refused(send(server, header=hs256(supabase)))
    assert supabase.user_calls == calls


# ---------- the server must not start without a login check ----------


def service_role_key():
    return jwt.encode({"role": "service_role"}, "x" * 40, algorithm="HS256")


@pytest.mark.parametrize("url,key", [
    ("", ""), ("   ", ""), ("https://your-project.supabase.co", ""), ("http://project.supabase.co", ""),
    ("project.supabase.co", ""), ("https://project.supabase.co/rest/v1", ""),
    ("https://project.supabase.co", "sb_secret_abc"), ("https://project.supabase.co", service_role_key()),
])
def test_bad_settings(monkeypatch, url, key):
    monkeypatch.setenv("SUPABASE_URL", url)
    monkeypatch.setenv("SUPABASE_ANON_KEY", key)
    with pytest.raises(SetupError) as e:
        load_settings()
    assert not key or key not in str(e.value)


def test_missing_settings_file(monkeypatch, tmp_path):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.setattr(auth, "ENV_FILE", tmp_path / "none")
    with pytest.raises(SetupError):
        load_settings()


def test_settings_from_a_file(monkeypatch, tmp_path):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    (tmp_path / "env").write_text("SUPABASE_URL=https://abc.supabase.co/\nSUPABASE_ANON_KEY=\n")
    monkeypatch.setattr(auth, "ENV_FILE", tmp_path / "env")
    assert load_settings() == Settings("https://abc.supabase.co", "")


def test_app_itself_refuses_to_start(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "")
    before = dict(app.state._state)
    with pytest.raises(SetupError):
        with TestClient(app):
            pass
    assert app.state._state == before


def test_no_start_when_logins_cannot_be_checked(supabase, monkeypatch):
    async def nothing(_):
        pass

    monkeypatch.setattr(supabase, "keys", [])
    with pytest.raises(SetupError, match="SUPABASE_ANON_KEY"):
        run(with_check(Settings(supabase.url), nothing))
    monkeypatch.setattr(supabase, "broken", True)
    with pytest.raises(SetupError, match="SUPABASE_URL"):
        run(with_check(Settings(supabase.url, "public-anon-key"), nothing))


# ---------- rate limit ----------


def test_rate_limit_is_20_a_minute_per_person(server, supabase):
    anna, bilal = supabase.token(sub="anna"), supabase.token(sub="bilal")
    assert [send(server, anna).status_code for _ in range(20)] == [200] * 20
    res = send(server, supabase.token(sub="anna"))  # a new token does not help
    assert res.status_code == 429 and res.json()["error"]["code"] == "rate_limited"
    assert 1 <= int(res.headers["Retry-After"]) <= 60
    assert send(server, bilal).status_code == 200


def test_rate_limit_window_and_memory():
    now = [0.0]
    limit = RateLimit(2, clock=lambda: now[0])
    limit.check("a")
    now[0] = 30
    limit.check("a")
    with pytest.raises(ApiError) as e:
        limit.check("a")
    assert e.value.headers == {"Retry-After": "30"}
    now[0] = 60
    limit.check("a")  # the first one is a minute old
    now[0] = 500
    limit.check("b")
    assert set(limit._times) == {"b"}
