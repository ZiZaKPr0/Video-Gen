from sqlmodel import Session, select

from apps.api.models import Job, JobStatus


def create_job_for_project(session: Session, project_id: int) -> Job:
    job = Job(project_id=project_id, status=JobStatus.pending, progress=0.0, current_step='created')
    session.add(job)
    session.commit()
    session.refresh(job)
    return job


def save_job(session: Session, job: Job) -> Job:
    session.add(job)
    session.commit()
    session.refresh(job)
    return job


def list_jobs(session: Session) -> list[Job]:
    return list(session.exec(select(Job).order_by(Job.created_at.desc())))


def get_job(session: Session, job_id: int) -> Job | None:
    return session.get(Job, job_id)
