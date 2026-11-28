from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

Status = Literal['pending', 'in_progress', 'completed']
class TaskInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    status: Status = 'pending'

    @field_validator('title')
    @classmethod
    def title_not_blank(cls, value):
        if not value.strip():
            raise ValueError('title must not be blank')
        return value

class StatusInput(BaseModel):
    status: Status

class TaskOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str | None
    status: Status
    created_at: datetime
    updated_at: datetime

    @field_validator('created_at', 'updated_at')
    @classmethod
    def utc(cls, value):
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)

class TaskList(BaseModel):
    items: list[TaskOutput]
    total: int
    offset: int
    limit: int

class DeleteResult(BaseModel):
    success: bool
    id: int
