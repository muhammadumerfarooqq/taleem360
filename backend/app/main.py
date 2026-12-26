"""TALEEM360 recognition server. LOCAL ONLY: it has no login check yet and must not go online."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .config import ALLOWED_HOSTS, ALLOWED_ORIGINS, API_PREFIX, VERSION
from .errors import install_error_handlers
from .routers import health, recognize
from .services.recognizer import Recognizer


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.recognizer = Recognizer()  # the AI models are loaded once, here
    yield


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
