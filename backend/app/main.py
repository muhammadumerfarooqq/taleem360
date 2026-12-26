"""TALEEM360 recognition server. LOCAL ONLY: it listens on this laptop. Every photo needs a signed-in person."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .config import ALLOWED_HOSTS, ALLOWED_ORIGINS, API_PREFIX, PHOTOS_PER_MINUTE, VERSION
from .errors import install_error_handlers
from .routers import health, recognize
from .services.auth import LoginCheck, load_settings
from .services.rate_limit import RateLimit
from .services.recognizer import Recognizer


@asynccontextmanager
async def lifespan(app: FastAPI):
    # First of all: without a working login check the server does not start.
    login = LoginCheck(load_settings())
    try:
        await login.start()
        app.state.login = login
        app.state.rate_limit = RateLimit(PHOTOS_PER_MINUTE)
        app.state.recognizer = Recognizer()  # the AI models are loaded once, here
        yield
    finally:
        await login.close()


app = FastAPI(title="TALEEM360 recognition", version=VERSION, lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)
install_error_handlers(app)
app.include_router(health.router, prefix=API_PREFIX)
app.include_router(recognize.router, prefix=API_PREFIX)
