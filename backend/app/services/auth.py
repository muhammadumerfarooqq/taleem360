"""Who is asking? Checks the Supabase access token of the signed-in person. There is no way to switch this off.

Two ways, both complete checks:
1. Tokens signed with the project's own key pair: checked here with the project's PUBLIC signing keys.
2. Older projects sign with a shared secret, which we never hold: Supabase itself is asked (/auth/v1/user).

Tokens and user details are never logged.
"""
import asyncio
import base64
import json
import logging
import os
import time
from dataclasses import dataclass
from urllib.parse import urlsplit

import httpx
import jwt
from dotenv import dotenv_values

from ..config import ENV_FILE
from ..errors import ApiError

log = logging.getLogger("uvicorn.error")

AUDIENCE = "authenticated"  # Supabase puts this in the token of every signed-in person
ALGORITHMS = {"ES256", "RS256", "EdDSA"}  # public-key signatures only
LEEWAY = 30  # seconds the two clocks may differ
KEYS_MAX_AGE = 600  # read the public keys again after 10 minutes
KEYS_MIN_GAP = 30  # but never more often than this, whatever tokens are sent
MAX_TOKEN = 16_384


class SetupError(RuntimeError):
    """The server must not start. The message is safe to show: it names settings, never their values."""


@dataclass(frozen=True)
class Settings:
    supabase_url: str
    anon_key: str = ""


def _is_secret_key(key: str) -> bool:
    if key.startswith("sb_secret_"):
        return True
    try:
        part = key.split(".")[1]
        return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))).get("role") == "service_role"
    except Exception:
        return False


def load_settings() -> Settings:
    """From the environment, or else from backend/.env."""
    file = dotenv_values(ENV_FILE)

    def value(name: str) -> str:
        return (os.environ.get(name, file.get(name)) or "").strip()

    url = value("SUPABASE_URL").rstrip("/")
    if not url:
        raise SetupError("SUPABASE_URL is missing. Copy backend/.env.example to backend/.env and fill it in.")
    try:
        parts = urlsplit(url)
        local = parts.hostname in ("127.0.0.1", "localhost")
        good = bool(parts.hostname) and (parts.scheme == "https" or (parts.scheme == "http" and local))
        good = good and not (parts.path or parts.query or parts.fragment or parts.username)
    except ValueError:
        good = False
    if not good or parts.hostname.startswith("your-project."):
        raise SetupError("SUPABASE_URL is not right. It must look like https://your-project.supabase.co, with your own project.")
    key = value("SUPABASE_ANON_KEY")
    if _is_secret_key(key):
        raise SetupError("SUPABASE_ANON_KEY holds the SECRET key. Remove it and use the public anon / publishable key.")
    return Settings(url, key)


def _unauthorized() -> ApiError:
    return ApiError(401, "unauthorized", "Sign in again: the access token is missing, expired or not valid.")


def _unavailable() -> ApiError:
    return ApiError(500, "server_error", "The sign-in could not be checked right now.")


class LoginCheck:
    def __init__(self, settings: Settings):
        self._auth_url = f"{settings.supabase_url}/auth/v1"
        self._anon_key = settings.anon_key
        self._keys: dict[str, jwt.PyJWK] = {}
        self._read_at = float("-inf")
        self._lock = asyncio.Lock()
        self._http = httpx.AsyncClient(timeout=8, follow_redirects=False)

    async def start(self) -> None:
        """Get the public keys. Raises SetupError if logins could not be checked."""
        try:
            await self._read_keys()
        except Exception:
            raise SetupError("The Supabase signing keys could not be read. Check SUPABASE_URL and the internet connection.") from None
        if not self._keys and not self._anon_key:
            raise SetupError("This Supabase project has no public signing keys, so SUPABASE_ANON_KEY (the public key) is needed in backend/.env.")

    async def close(self) -> None:
        await self._http.aclose()

    async def _read_keys(self) -> None:
        self._read_at = time.monotonic()
        res = await self._http.get(f"{self._auth_url}/.well-known/jwks.json")
        res.raise_for_status()
        keys = {}
        for item in res.json()["keys"]:
            if item.get("kty") not in ("EC", "RSA", "OKP") or not item.get("kid"):
                continue
            try:
                key = jwt.PyJWK(item)
            except jwt.PyJWTError:
                continue
            if key.algorithm_name in ALGORITHMS:
                keys[item["kid"]] = key
        self._keys = keys

    async def _key(self, kid: object) -> jwt.PyJWK | None:
        if not isinstance(kid, str):
            return None
        async with self._lock:
            age = time.monotonic() - self._read_at
            if age > KEYS_MAX_AGE or (kid not in self._keys and age > KEYS_MIN_GAP):
                try:
                    await self._read_keys()
                except Exception as e:
                    log.warning("signing keys could not be read again: %s", type(e).__name__)
            return self._keys.get(kid)

    async def user_id(self, authorization: str | None) -> str:
        """The id of the signed-in person, or ApiError 401."""
        scheme, _, token = (authorization or "").partition(" ")
        token = token.strip()
        if scheme.lower() != "bearer" or not token or len(token) > MAX_TOKEN:
            raise _unauthorized()
        try:
            header = jwt.get_unverified_header(token)  # only used to choose the way to check
        except jwt.PyJWTError:
            raise _unauthorized() from None
        if header.get("alg") == "HS256":
            return await self._ask_supabase(token)
        key = await self._key(header.get("kid"))
        if key is None:
            raise _unauthorized()
        try:
            claims = jwt.decode(
                token,
                key=key,
                algorithms=[key.algorithm_name],
                audience=AUDIENCE,
                issuer=self._auth_url,
                leeway=LEEWAY,
                options={"require": ["exp", "iss", "aud", "sub"]},
            )
        except jwt.PyJWTError:
            raise _unauthorized() from None
        return self._person(claims.get("sub"), claims.get("role"))

    async def _ask_supabase(self, token: str) -> str:
        if not self._anon_key:
            log.warning("a token signed with a shared secret was refused: SUPABASE_ANON_KEY is not set")
            raise _unauthorized()
        # Obvious misfits (expired, another project, an API key) are not worth a question to Supabase.
        checks = {"verify_signature": False, "verify_exp": True, "verify_iss": True, "verify_aud": True, "require": ["exp", "iss", "aud", "sub"]}
        try:
            jwt.decode(token, audience=AUDIENCE, issuer=self._auth_url, leeway=LEEWAY, options=checks)
        except jwt.PyJWTError:
            raise _unauthorized() from None
        try:
            res = await self._http.get(f"{self._auth_url}/user", headers={"apikey": self._anon_key, "Authorization": f"Bearer {token}"})
            if res.status_code in (400, 401, 403, 404):
                raise _unauthorized()
            res.raise_for_status()
            user = res.json()
            if user.get("aud") != AUDIENCE:
                raise _unauthorized()
            return self._person(user.get("id"), user.get("role"))
        except ApiError:
            raise
        except Exception as e:
            log.warning("Supabase could not be asked: %s", type(e).__name__)
            raise _unavailable() from None

    @staticmethod
    def _person(user_id: object, role: object) -> str:
        # The anon and service_role API keys are tokens too, but not a signed-in person.
        if role != "authenticated" or not isinstance(user_id, str) or not user_id:
            raise _unauthorized()
        return user_id
