from sanic import Blueprint
from sanic.request import Request
from sanic_ext import openapi

from app.core import response as resp
from app.schemas.todo import TodoCreate, TodoUpdate
from app.services import todo_service

todo_bp = Blueprint("todos", url_prefix="/todos")


@todo_bp.post("/")
@openapi.body(TodoCreate)
async def create_todo(request: Request):
    data = TodoCreate.model_validate(request.json)

    result = await todo_service.create_todo(request.ctx.session, data)

    return resp.success(result.model_dump(mode="json"), status=201)


@todo_bp.get("/")
async def list_todos(request: Request):
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 20))

    result = await todo_service.list_todos(request.ctx.session, page, limit)

    return resp.success(result.model_dump(mode="json"))


@todo_bp.get("/<todo_id:int>")
async def get_todo(request: Request, todo_id: int):
    result = await todo_service.get_todo(
        request.ctx.session,
        todo_id,
    )

    return resp.success(result.model_dump(mode="json"))


@todo_bp.put("/<todo_id:int>")
@openapi.body(TodoUpdate)
async def update_todo(request: Request, todo_id: int):
    data = TodoUpdate.model_validate(request.json)

    result = await todo_service.update_todo(request.ctx.session, todo_id, data)

    return resp.success(result.model_dump(mode="json"))


@todo_bp.delete("/<todo_id:int>")
async def delete_todo(request: Request, todo_id: int):
    result = await todo_service.delete_todo(request.ctx.session, todo_id)

    return resp.success(result.model_dump(mode="json"))


@todo_bp.post("/<todo_id:int>/restore")
async def restore_todo(request: Request, todo_id: int):
    result = await todo_service.restore_todo(request.ctx.session, todo_id)

    return resp.success(result.model_dump(mode="json"))
