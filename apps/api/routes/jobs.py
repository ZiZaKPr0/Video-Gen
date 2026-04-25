from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session

from apps.api.db import get_session
from apps.api.models import JobRead
from apps.api.routes.jobs_service import get_job as get_job_record
from apps.api.routes.jobs_service import list_jobs

router = APIRouter()


@router.get('', response_model=list[JobRead])
def get_jobs(
    session: Session = Depends(get_session),
    project_id: int | None = Query(default=None),
) -> list[JobRead]:
    jobs = list_jobs(session)
    if project_id is None:
        return jobs
    return [job for job in jobs if job.project_id == project_id]


@router.get('/{job_id}', response_model=JobRead)
def get_job(job_id: int, session: Session = Depends(get_session)) -> JobRead:
    job = get_job_record(session, job_id)
    if not job:
        raise HTTPException(status_code=404, detail='Job not found')
    return job
