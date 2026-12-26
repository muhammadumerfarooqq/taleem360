"""Start with `python -m app` from the backend folder. Always listens on this laptop only."""
import asyncio
import sys

import uvicorn

from .config import HOST, PORT
from .services.auth import LoginCheck, SetupError, load_settings


async def check_login_setup() -> None:
    login = LoginCheck(load_settings())
    try:
        await login.start()
    finally:
        await login.close()


if __name__ == "__main__":
    try:
        asyncio.run(check_login_setup())  # a clear message here; app/main.py checks again
    except SetupError as e:
        sys.exit(f"The server did not start. {e}")
    uvicorn.run("app.main:app", host=HOST, port=PORT)
