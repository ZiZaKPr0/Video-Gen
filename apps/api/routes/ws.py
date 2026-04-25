import asyncio

from fastapi import APIRouter, WebSocket
from sqlmodel import Session

from apps.api.db import engine
from apps.api.models import JobStatus
from apps.api.routes.jobs_service import get_job as get_job_record

router = APIRouter()


@router.websocket('/ws/jobs/{job_id}')
async def job_updates(websocket: WebSocket, job_id: int) -> None:
    await websocket.accept()
    try:
        while True:
            with Session(engine) as session:
                job = get_job_record(session, job_id)
                if not job:
                    await websocket.send_json({'job_id': job_id, 'status': 'not_found'})
                    break

                await websocket.send_json(
                    {
                        'job_id': job.id,
                        'status': job.status.value,
                        'progress': job.progress,
                        'current_step': job.current_step,
                        'error': job.error,
                    }
                )

                if job.status in {JobStatus.failed, JobStatus.completed}:
                    break
            await asyncio.sleep(2)
    finally:
        await websocket.close()
