import uvicorn
from litestar import Litestar, post

@post("/", sync_to_thread=False)
def test() -> dict[str, str]:
    return { "test": "test" }

app = Litestar([test])

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)