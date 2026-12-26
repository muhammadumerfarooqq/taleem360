"""The tests never use a real project: a small fake Supabase runs on this laptop, with keys made here."""
import json
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient
from jwt.algorithms import ECAlgorithm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.main import app  # noqa: E402

SHARED_SECRET = uuid.uuid4().hex * 2


class FakeSupabase:
    def __init__(self):
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.kid = "test-key"
        self.keys = [self.public_jwk(self.key, self.kid)]
        self.user_calls = 0
        self.key_calls = 0
        self.broken = False
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                status, body = fake.answer(self.path, self.headers)
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *_):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    @staticmethod
    def public_jwk(private_key, kid):
        return {**ECAlgorithm.to_jwk(private_key.public_key(), as_dict=True), "kid": kid, "alg": "ES256", "use": "sig"}

    def answer(self, path, headers):
        if self.broken:
            return 503, {}
        if path == "/auth/v1/.well-known/jwks.json":
            self.key_calls += 1
            return 200, {"keys": self.keys}
        if path == "/auth/v1/user":  # what the real one does for tokens signed with the shared secret
            self.user_calls += 1
            try:
                claims = jwt.decode(headers["Authorization"].split()[1], SHARED_SECRET, algorithms=["HS256"], audience="authenticated")
            except jwt.PyJWTError:
                return 403, {"code": 403, "error_code": "bad_jwt"}
            return 200, {"id": claims["sub"], "aud": claims["aud"], "role": claims["role"], "email": "private@example.com"}
        return 404, {}

    def claims(self, **changes):
        now = int(time.time())
        claims = {"iss": f"{self.url}/auth/v1", "sub": str(uuid.uuid4()), "aud": "authenticated", "role": "authenticated", "iat": now, "exp": now + 3600, **changes}
        return {k: v for k, v in claims.items() if v is not None}

    def token(self, key=None, kid=None, **changes):
        return jwt.encode(self.claims(**changes), key or self.key, algorithm="ES256", headers={"kid": kid or self.kid})


@pytest.fixture(scope="session")
def supabase():
    fake = FakeSupabase()
    yield fake
    fake.server.shutdown()


@pytest.fixture(scope="session")
def server(supabase):
    """The real server code, started once with the real AI models. Sends no token by itself."""
    with pytest.MonkeyPatch.context() as env:
        # Set here, so a real backend/.env is never used by the tests.
        env.setenv("SUPABASE_URL", supabase.url)
        env.setenv("SUPABASE_ANON_KEY", "")
        with TestClient(app, base_url="http://127.0.0.1:8000", raise_server_exceptions=False) as c:
            yield c


@pytest.fixture
def client(server, supabase):
    """Signed in, as a new person for every request (so the rate limit does not get in the way)."""

    def sign_in(request):
        request.headers.setdefault("Authorization", f"Bearer {supabase.token()}")
        return request

    server.auth = sign_in
    yield server
    server.auth = None
