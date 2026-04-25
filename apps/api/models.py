from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from sqlalchemy import JSON, Column
from sqlmodel import Field, SQLModel


class JobStatus(str, Enum):
    pending = 'pending'
    running = 'running'
    failed = 'failed'
    completed = 'completed'


class ProjectBase(SQLModel):
    name: str
    brief: str | None = None
    provider_config: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))


class Project(ProjectBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ProjectCreate(ProjectBase):
    pass


class ProjectRead(ProjectBase):
    id: int
    created_at: datetime


class Job(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    project_id: int = Field(index=True)
    external_job_id: str | None = None
    status: JobStatus = Field(default=JobStatus.pending)
    current_step: str | None = None
    progress: float = 0.0
    error: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class JobRead(SQLModel):
    id: int
    project_id: int
    external_job_id: str | None
    status: JobStatus
    current_step: str | None
    progress: float
    error: str | None
    created_at: datetime


class StoryboardRequest(SQLModel):
    brief: str
    duration: int = 30
    n_shots: int = 4


class StoryboardShot(SQLModel):
    order: int
    image_prompt: str
    video_prompt: str
    duration: int


class StoryboardResponse(SQLModel):
    shots: list[StoryboardShot]


class TowerStatus(SQLModel):
    online: bool
    uptime: str | None = None
    gpu_busy: bool = False
