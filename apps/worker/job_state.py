from __future__ import annotations

from sqlmodel import Session, select

from apps.api.db import engine
from apps.api.models import Job, JobStatus, Project


def get_project(project_id: int) -> Project | None:
    with Session(engine) as session:
        return session.get(Project, project_id)


def update_job_by_external_id(
    external_job_id: str,
    *,
    status: JobStatus | None = None,
    current_step: str | None = None,
    progress: float | None = None,
    error: str | None = None,
) -> Job | None:
    with Session(engine) as session:
        statement = select(Job).where(Job.external_job_id == external_job_id)
        job = session.exec(statement).first()
        if not job:
            return None

        if status is not None:
            job.status = status
        if current_step is not None:
            job.current_step = current_step
        if progress is not None:
            job.progress = max(0.0, min(1.0, progress))
        if error is not None:
            job.error = error

        session.add(job)
        session.commit()
        session.refresh(job)
        return job
