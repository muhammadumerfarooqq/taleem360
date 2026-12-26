import logging

from fastapi import APIRouter, Request
from starlette.concurrency import run_in_threadpool
from starlette.requests import ClientDisconnect

from ..errors import ApiError
from ..services.photo import discard_body, read_photo

router = APIRouter()
log = logging.getLogger("uvicorn.error")


@router.post("/recognize")
async def recognize(request: Request):
    state = request.app.state
    try:
        try:
            # The login comes first: nothing of the photo is read before it is accepted.
            state.rate_limit.check(await state.login.user_id(request.headers.get("authorization")))
        except ApiError:
            await discard_body(request)
            raise
        photo = await read_photo(request)
        return await run_in_threadpool(state.recognizer.recognize, photo)
    except (ApiError, ClientDisconnect):
        raise
    except Exception as e:
        # Only the kind of error: never the photo, its name or a stack trace.
        log.error("recognize failed: %s", type(e).__name__)
        raise ApiError(500, "server_error", "Something went wrong on the server.") from None
