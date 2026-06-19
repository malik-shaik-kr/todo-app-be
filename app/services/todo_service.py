from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import TodoAlreadyDeletedError, TodoNotDeletedError, TodoNotFoundError
from app.models.todo import Todo
from app.repositories import todo_repo
from app.schemas.todo import TodoCreate, TodoListResponse, TodoResponse, TodoUpdate


async def create_todo(session: AsyncSession, data: TodoCreate) -> TodoResponse:
    todo = await todo_repo.create(session, data)
    return TodoResponse.model_validate(todo)


async def get_todo(session: AsyncSession, todo_id: int) -> TodoResponse:
    todo = await todo_repo.get_by_id(session, todo_id)
    if todo is None:
        raise TodoNotFoundError(todo_id)
    return TodoResponse.model_validate(todo)


async def list_todos(session: AsyncSession, page: int, limit: int) -> TodoListResponse:
    items, total = await todo_repo.list_all(session, page, limit)
    return TodoListResponse(
        items=[TodoResponse.model_validate(t) for t in items],
        total=total,
        page=page,
        limit=limit,
    )


async def update_todo(session: AsyncSession, todo_id: int, data: TodoUpdate) -> TodoResponse:
    todo = await _get_active_todo(session, todo_id)
    todo = await todo_repo.update(session, todo, data)
    return TodoResponse.model_validate(todo)


async def delete_todo(session: AsyncSession, todo_id: int) -> TodoResponse:
    todo = await todo_repo.get_by_id(session, todo_id)
    if todo is None:
        raise TodoNotFoundError(todo_id)
    if todo.deleted_at is not None:
        raise TodoAlreadyDeletedError(todo_id)
    todo = await todo_repo.soft_delete(session, todo)
    return TodoResponse.model_validate(todo)


async def restore_todo(session: AsyncSession, todo_id: int) -> TodoResponse:
    todo = await todo_repo.get_by_id(session, todo_id)
    if todo is None:
        raise TodoNotFoundError(todo_id)
    if todo.deleted_at is None:
        raise TodoNotDeletedError(todo_id)
    todo = await todo_repo.restore(session, todo)
    return TodoResponse.model_validate(todo)


async def _get_active_todo(session: AsyncSession, todo_id: int) -> Todo:
    todo = await todo_repo.get_by_id(session, todo_id)
    if todo is None:
        raise TodoNotFoundError(todo_id)
    return todo
