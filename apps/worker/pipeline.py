from typing import Any

from apps.api.models import JobStatus
from apps.api.settings import get_settings
from apps.worker.job_state import get_project, update_job_by_external_id
from apps.worker.steps.assemble import run_assemble
from apps.worker.steps.audio_music import run_audio_music
from apps.worker.steps.audio_tts import run_audio_tts
from apps.worker.steps.comfy_inpaint import run_comfy_inpaint
from apps.worker.steps.flowframes import run_flowframes
from apps.worker.steps.generate_image import run_generate_image
from apps.worker.steps.generate_video import run_generate_video
from apps.worker.steps.upscale import run_upscale


async def run_pipeline(ctx: dict[str, Any], project_id: int) -> dict[str, Any]:
    project = get_project(project_id)
    if project is None:
        raise ValueError(f'Project {project_id} not found')

    settings = get_settings()
    external_job_id = str(ctx.get('job_id', ''))

    state: dict[str, Any] = {
        'project_id': project_id,
        'project_name': project.name,
        'project_brief': project.brief,
        'provider_config': project.provider_config or {},
        'data_dir': settings.data_dir,
    }

    if external_job_id:
        update_job_by_external_id(
            external_job_id,
            status=JobStatus.running,
            current_step='pipeline_started',
            progress=0.01,
            error='',
        )

    steps = (
        run_generate_image,
        run_generate_video,
        run_comfy_inpaint,
        run_upscale,
        run_flowframes,
        run_audio_tts,
        run_audio_music,
        run_assemble,
    )

    try:
        for index, step in enumerate(steps, start=1):
            step_name = step.__name__.replace('run_', '')
            if external_job_id:
                update_job_by_external_id(
                    external_job_id,
                    status=JobStatus.running,
                    current_step=step_name,
                    progress=index / (len(steps) + 1),
                )
            state = await step(ctx, state)
    except Exception as exc:
        if external_job_id:
            update_job_by_external_id(
                external_job_id,
                status=JobStatus.failed,
                current_step='pipeline_failed',
                progress=1.0,
                error=str(exc),
            )
        raise

    if external_job_id:
        update_job_by_external_id(
            external_job_id,
            status=JobStatus.completed,
            current_step='pipeline_completed',
            progress=1.0,
            error='',
        )

    return state
