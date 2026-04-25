from arq.connections import RedisSettings

from apps.api.settings import get_settings
from apps.worker.pipeline import run_pipeline

settings = get_settings()


class WorkerSettings:
    functions = [run_pipeline]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    max_jobs = 10
    job_timeout = 60 * 60
