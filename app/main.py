from sanic import Sanic
from sanic.request import Request

from app.api.todo import todo_bp
from app.core import response as resp
from app.core.config import settings
from app.core.errors import (
    TodoAlreadyDeletedError,
    TodoNotDeletedError,
    TodoNotFoundError,
)
from app.db.session import AsyncSessionLocal, engine
from app.models import Todo  # noqa: F401 — registers model with Base.metadata

app = Sanic("todo-app")


@app.before_server_start
async def setup_db(app, loop):
    from app.db.base import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.middleware("request")
async def open_session(request: Request):
    request.ctx.session = AsyncSessionLocal()


@app.middleware("response")
async def close_session(request: Request, response):
    await request.ctx.session.close()


@app.exception(TodoNotFoundError)
async def handle_not_found(request: Request, exc: TodoNotFoundError):
    return resp.error(str(exc), status=404)


@app.exception(TodoAlreadyDeletedError)
async def handle_already_deleted(request: Request, exc: TodoAlreadyDeletedError):
    return resp.error(str(exc), status=409)


@app.exception(TodoNotDeletedError)
async def handle_not_deleted(request: Request, exc: TodoNotDeletedError):
    return resp.error(str(exc), status=409)


app.blueprint(todo_bp)


if __name__ == "__main__":
    app.run(host=settings.APP_HOST, port=settings.APP_PORT, debug=settings.DEBUG)
