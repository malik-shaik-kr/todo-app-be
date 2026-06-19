import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.base import Base
from app.models import Todo  # noqa: F401 — registers model with metadata
from app.schemas.todo import TodoCreate, TodoUpdate
from app.services import todo_service
from app.core.errors import TodoAlreadyDeletedError, TodoNotDeletedError, TodoNotFoundError

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def session():
    engine = create_async_engine(TEST_DB_URL, future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)
    async with factory() as s:
        yield s

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.mark.asyncio
async def test_create_todo(session):
    data = TodoCreate(title="Buy milk", tags=["grocery"])
    result = await todo_service.create_todo(session, data)
    assert result.id is not None
    assert result.title == "Buy milk"
    assert result.tags == ["grocery"]
    assert result.completed is False
    assert result.priority == "medium"
    assert result.deleted_at is None


@pytest.mark.asyncio
async def test_get_todo(session):
    data = TodoCreate(title="Test todo")
    created = await todo_service.create_todo(session, data)
    fetched = await todo_service.get_todo(session, created.id)
    assert fetched.id == created.id
    assert fetched.title == "Test todo"


@pytest.mark.asyncio
async def test_get_todo_not_found(session):
    with pytest.raises(TodoNotFoundError):
        await todo_service.get_todo(session, 9999)


@pytest.mark.asyncio
async def test_list_todos(session):
    for i in range(5):
        await todo_service.create_todo(session, TodoCreate(title=f"Todo {i}"))

    result = await todo_service.list_todos(session, page=1, limit=3)
    assert result.total == 5
    assert len(result.items) == 3
    assert result.page == 1
    assert result.limit == 3


@pytest.mark.asyncio
async def test_list_todos_pagination(session):
    for i in range(5):
        await todo_service.create_todo(session, TodoCreate(title=f"Todo {i}"))

    page2 = await todo_service.list_todos(session, page=2, limit=3)
    assert len(page2.items) == 2


@pytest.mark.asyncio
async def test_update_todo(session):
    created = await todo_service.create_todo(session, TodoCreate(title="Original"))
    updated = await todo_service.update_todo(
        session, created.id, TodoUpdate(title="Updated", completed=True)
    )
    assert updated.title == "Updated"
    assert updated.completed is True


@pytest.mark.asyncio
async def test_update_todo_not_found(session):
    with pytest.raises(TodoNotFoundError):
        await todo_service.update_todo(session, 9999, TodoUpdate(title="x"))


@pytest.mark.asyncio
async def test_soft_delete_todo(session):
    created = await todo_service.create_todo(session, TodoCreate(title="To delete"))
    deleted = await todo_service.delete_todo(session, created.id)
    assert deleted.deleted_at is not None

    # Soft-deleted todos are excluded from list
    result = await todo_service.list_todos(session, page=1, limit=20)
    assert all(t.id != created.id for t in result.items)


@pytest.mark.asyncio
async def test_soft_delete_already_deleted(session):
    created = await todo_service.create_todo(session, TodoCreate(title="To double delete"))
    await todo_service.delete_todo(session, created.id)
    with pytest.raises(TodoAlreadyDeletedError):
        await todo_service.delete_todo(session, created.id)


@pytest.mark.asyncio
async def test_restore_todo(session):
    created = await todo_service.create_todo(session, TodoCreate(title="To restore"))
    await todo_service.delete_todo(session, created.id)
    restored = await todo_service.restore_todo(session, created.id)
    assert restored.deleted_at is None

    result = await todo_service.list_todos(session, page=1, limit=20)
    assert any(t.id == created.id for t in result.items)


@pytest.mark.asyncio
async def test_restore_active_todo(session):
    created = await todo_service.create_todo(session, TodoCreate(title="Active"))
    with pytest.raises(TodoNotDeletedError):
        await todo_service.restore_todo(session, created.id)
