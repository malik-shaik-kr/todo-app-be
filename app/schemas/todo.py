from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False
    priority: Literal["low", "medium", "high"] = "medium"
    due_date: Optional[datetime] = None
    tags: list[str] = Field(default_factory=list)


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    priority: Optional[Literal["low", "medium", "high"]] = None
    due_date: Optional[datetime] = None
    tags: Optional[list[str]] = None


class TodoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    completed: bool
    priority: str
    due_date: Optional[datetime]
    tags: list[str]
    created_at: datetime
    updated_at: Optional[datetime]
    deleted_at: Optional[datetime]


class TodoListResponse(BaseModel):
    items: list[TodoResponse]
    total: int
    page: int
    limit: int
