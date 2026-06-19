from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.todo import Todo
from app.schemas.todo import TodoCreate, TodoUpdate


async def create(session: AsyncSession, data: TodoCreate) -> Todo:
    todo = Todo(**data.model_dump())
    session.add(todo)
    await session.commit()
    await session.refresh(todo)
    return todo


async def get_by_id(session: AsyncSession, todo_id: int) -> Todo | None:
    result = await session.execute(select(Todo).where(Todo.id == todo_id))
    return result.scalar_one_or_none()


async def list_all(session: AsyncSession, page: int, limit: int) -> tuple[list[Todo], int]:
    base_query = select(Todo).where(Todo.deleted_at.is_(None))

    count_result = await session.execute(
        select(func.count()).select_from(base_query.subquery())
    )
    total = count_result.scalar_one()

    offset = (page - 1) * limit
    result = await session.execute(base_query.offset(offset).limit(limit))
    items = list(result.scalars().all())

    return items, total


async def update(session: AsyncSession, todo: Todo, data: TodoUpdate) -> Todo:
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(todo, field, value)
    todo.updated_at = datetime.now(timezone.utc)
    await session.commit()
    await session.refresh(todo)
    return todo


async def soft_delete(session: AsyncSession, todo: Todo) -> Todo:
    todo.deleted_at = datetime.now(timezone.utc)
    await session.commit()
    await session.refresh(todo)
    return todo


async def restore(session: AsyncSession, todo: Todo) -> Todo:
    todo.deleted_at = None
    todo.updated_at = datetime.now(timezone.utc)
    await session.commit()
    await session.refresh(todo)
    return todo
