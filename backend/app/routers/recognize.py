import logging

from fastapi import APIRouter, Request
from starlette.concurrency import run_in_threadpool
from starlette.requests import ClientDisconnect

from ..errors import ApiError
from ..services.photo import read_photo

router = APIRouter()
log = logging.getLogger("uvicorn.error")


# TODO(next step): check the student's Supabase access token here before this server may go online.
@router.post("/recognize")
async def recognize(request: Request):
    try:
        photo = await read_photo(request)
        return await run_in_threadpool(request.app.state.recognizer.recognize, photo)
    except (ApiError, ClientDisconnect):
        raise
    except Exception as e:
        # Only the kind of error: never the photo, its name or a stack trace.
        log.error("recognize failed: %s", type(e).__name__)
        raise ApiError(500, "server_error", "Something went wrong on the server.") from None
