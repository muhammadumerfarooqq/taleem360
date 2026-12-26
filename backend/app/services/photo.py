"""Read the uploaded photo safely. The photo stays in memory: it is never written to disk or logged."""
import asyncio
from io import BytesIO

from PIL import Image, ImageOps
from starlette.datastructures import Headers, UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser
from starlette.requests import Request

from ..config import MAX_BODY_BYTES, MAX_DISCARD_BYTES, MAX_PHOTO_BYTES, MAX_PIXELS, MAX_SIDE
from ..errors import ApiError


def too_large(message: str = "The photo is larger than 5 MB.") -> ApiError:
    return ApiError(413, "too_large", message)


def invalid_image() -> ApiError:
    return ApiError(400, "invalid_image", "The photo is missing or is not a readable JPEG or PNG.")


class InMemoryParser(MultiPartParser):
    # Starlette normally moves uploads over 1 MB to a temporary file. This limit is above the largest
    # body we accept, so that never happens.
    spool_max_size = MAX_BODY_BYTES + 1


async def read_body(request: Request) -> bytes:
    body = bytearray()
    received = 0
    async for chunk in request.stream():
        received += len(chunk)
        if received > MAX_DISCARD_BYTES:
            break
        if received <= MAX_BODY_BYTES:
            body += chunk
        else:
            body.clear()
    if received > MAX_BODY_BYTES:
        raise too_large()
    return bytes(body)


async def discard_body(request: Request) -> None:
    """Throw away a refused upload unseen, so the sender gets the clean error and not a broken connection."""

    async def drain():
        received = 0
        async for chunk in request.stream():
            received += len(chunk)
            if received > MAX_BODY_BYTES:
                break

    try:
        await asyncio.wait_for(drain(), timeout=10)
    except TimeoutError:
        pass


async def read_photo(request: Request) -> bytes:
    """The bytes of the form field `photo`."""
    content_type = request.headers.get("content-type", "")
    body = await read_body(request)
    if not content_type.lower().startswith("multipart/form-data"):
        raise ApiError(400, "invalid_request", "Send the photo as multipart/form-data in the field 'photo'.")

    async def chunks():
        yield body

    try:
        form = await InMemoryParser(Headers({"content-type": content_type}), chunks(), max_files=1, max_fields=5).parse()
    except (MultiPartException, KeyError, ValueError):
        raise ApiError(400, "invalid_request", "The form could not be read.") from None
    try:
        photo = form.get("photo")
        if not isinstance(photo, UploadFile):
            raise invalid_image()
        data = await photo.read()
    finally:
        await form.close()
    if len(data) > MAX_PHOTO_BYTES:
        raise too_large()
    return data


def decode_photo(data: bytes) -> Image.Image:
    """Trusts the content, not the file name or type the client claims. Size is checked before decoding."""
    try:
        with Image.open(BytesIO(data), formats=["JPEG", "PNG"]) as im:
            if max(im.size) > MAX_SIDE or im.width * im.height > MAX_PIXELS:
                raise too_large("The photo has too many pixels.")
            return ImageOps.exif_transpose(im).convert("RGB")
    except ApiError:
        raise
    except Image.DecompressionBombError:  # Pillow's own guard against absurd sizes
        raise too_large("The photo has too many pixels.") from None
    except Exception:  # Pillow raises many different errors for damaged files
        raise invalid_image() from None
