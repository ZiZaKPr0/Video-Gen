from arq import create_pool
from arq.connections import RedisSettings

from apps.api.settings import get_settings


async def enqueue_pipeline(project_id: int, job_id: int) -> str:
    settings = get_settings()
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    pool = await create_pool(redis_settings)
    try:
        queued = await pool.enqueue_job('run_pipeline', project_id)
        if queued is None:
            raise RuntimeError('Queue rejected job')
        return queued.job_id
    finally:
        await pool.aclose()
