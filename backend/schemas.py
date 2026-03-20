from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.models import TaskStatus
from backend.utils.validators import normalize_description, normalize_title


class TaskCreate(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("title", mode="before")
    @classmethod
    def _validate_title(cls, v):
        return normalize_title(v)

    @field_validator("description", mode="before")
    @classmethod
    def _validate_description(cls, v):
        return normalize_description(v)


class TaskUpdateStatus(BaseModel):
    status: TaskStatus

    @field_validator("status", mode="before")
    @classmethod
    def _validate_status(cls, v):
        if isinstance(v, TaskStatus):
            return v
        return TaskStatus(str(v))


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: TaskStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DeleteResponse(BaseModel):
    success: bool = True
    deleted_id: int

