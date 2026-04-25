from __future__ import annotations

from pathlib import Path
from typing import Any

from apps.worker.providers.comfyui import run_workflow
from apps.worker.steps._base import _pass_step
from apps.worker.workflow_utils import load_workflow, render_workflow


async def run_comfy_inpaint(ctx: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    provider_config = state.get('provider_config', {})
    selected = provider_config.get('inpaint', 'local:comfyui')
    if selected != 'local:comfyui':
        return await _pass_step('comfy_inpaint_skipped_provider', ctx, state)

    source_video = state.get('video_raw_path')
    if not source_video:
        return await _pass_step('comfy_inpaint_skipped_no_video', ctx, state)

    workflow = load_workflow(Path('workflows') / 'inpaint_face.json')
    if not workflow:
        return await _pass_step('comfy_inpaint_skipped_no_workflow', ctx, state)

    output_dir = Path(source_video).parent
    rendered = render_workflow(
        workflow,
        {
            'video_path': source_video,
            'prompt': state.get('project_brief') or 'repair face and hands',
        },
    )
    result = await run_workflow(
        {
            'workflow': rendered,
            'output_dir': str(output_dir),
            'monitor_progress': True,
        }
    )
    candidates = [file for file in result.get('downloaded_files', []) if file.lower().endswith('.mp4')]
    if candidates:
        state['video_raw_path'] = candidates[0]
        return await _pass_step('comfy_inpaint', ctx, state)

    return await _pass_step('comfy_inpaint_no_output', ctx, state)
