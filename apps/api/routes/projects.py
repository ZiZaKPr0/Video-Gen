from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from apps.api.db import get_session
from apps.api.models import JobRead, JobStatus, Project, ProjectCreate, ProjectRead
from apps.api.routes.jobs_service import create_job_for_project
from apps.api.routes.jobs_service import save_job
from apps.api.queue import enqueue_pipeline

router = APIRouter()


@router.post('', response_model=ProjectRead)
async def create_project(payload: ProjectCreate, session: Session = Depends(get_session)) -> ProjectRead:
    project = Project.model_validate(payload)
    session.add(project)
    session.commit()
    session.refresh(project)
    job = create_job_for_project(session, project.id)
    try:
        job.external_job_id = await enqueue_pipeline(project.id, job.id)
        job.current_step = 'queued'
    except Exception as exc:
        job.status = JobStatus.failed
        job.error = f'Queue error: {exc}'
        job.current_step = 'queue_failed'
    save_job(session, job)
    return project


@router.get('', response_model=list[ProjectRead])
def get_projects(session: Session = Depends(get_session)) -> list[ProjectRead]:
    return list(session.exec(select(Project).order_by(Project.created_at.desc())))


@router.get('/{project_id}', response_model=ProjectRead)
def get_project(project_id: int, session: Session = Depends(get_session)) -> ProjectRead:
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail='Project not found')
    return project


@router.post('/{project_id}/enqueue', response_model=JobRead)
async def enqueue_project(project_id: int, session: Session = Depends(get_session)) -> JobRead:
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail='Project not found')

    job = create_job_for_project(session, project_id)
    try:
        job.external_job_id = await enqueue_pipeline(project_id, job.id)
        job.current_step = 'queued'
    except Exception as exc:
        job.status = JobStatus.failed
        job.error = f'Queue error: {exc}'
        job.current_step = 'queue_failed'
    save_job(session, job)
    return job
