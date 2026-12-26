"""Start with `python -m app` from the backend folder. Always listens on this laptop only."""
import uvicorn

from .config import HOST, PORT

if __name__ == "__main__":
    uvicorn.run("app.main:app", host=HOST, port=PORT)
