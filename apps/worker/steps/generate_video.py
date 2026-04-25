from pathlib import Path
from typing import Any

import httpx

from apps.worker.providers.comfyui import run_workflow
from apps.worker.providers.fal import submit_video
from apps.worker.providers.replicate import run_model
from apps.worker.steps._base import _pass_step
from apps.worker.workflow_utils import load_workflow, render_workflow


async def run_generate_video(ctx: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    project_id = state['project_id']
    provider_config = state.get('provider_config', {})
    selected = provider_config.get('video', 'local:comfyui')
    project_root = Path(state['data_dir']) / 'projects' / str(project_id)
    shot_dir = project_root / 'shots' / '01'
    shot_dir.mkdir(parents=True, exist_ok=True)

    # If an external generator already dropped a raw clip, continue from it.
    default_raw = shot_dir / 'clip_raw.mp4'
    if default_raw.exists():
        state['video_raw_path'] = str(default_raw)
        return await _pass_step('generate_video_existing_raw', ctx, state)

    prompt = state.get('project_brief') or f'Video for {state.get("project_name", project_id)}'

    if selected == 'local:comfyui':
        workflow = load_workflow(Path('workflows') / 'wan22_t2v.json')
        if workflow:
            rendered = render_workflow(workflow, {'prompt': prompt, 'image_path': state.get('image_path') or ''})
            result = await run_workflow(
                {
                    'workflow': rendered,
                    'output_dir': str(shot_dir),
                    'monitor_progress': True,
                }
            )
            candidates = [file for file in result.get('downloaded_files', []) if file.lower().endswith('.mp4')]
            if candidates:
                state['video_raw_path'] = candidates[0]
                return await _pass_step('generate_video_comfy', ctx, state)

    if selected == 'cloud:fal':
        result = await submit_video({'prompt': prompt, 'duration': 5})
        url = (
            result.get('result', {}).get('video', {}).get('url')
            if isinstance(result.get('result'), dict)
            else None
        )
        if url:
            async with httpx.AsyncClient(timeout=120) as client:
                response = await client.get(url)
                response.raise_for_status()
                default_raw.write_bytes(response.content)
            state['video_raw_path'] = str(default_raw)
            return await _pass_step('generate_video_fal', ctx, state)

    if selected == 'cloud:replicate':
        result = await run_model({'model': 'kwaivgi/kling-v2.1', 'prompt': prompt})
        output = result.get('output')
        if isinstance(output, str) and output.startswith('http'):
            async with httpx.AsyncClient(timeout=120) as client:
                response = await client.get(output)
                response.raise_for_status()
                default_raw.write_bytes(response.content)
            state['video_raw_path'] = str(default_raw)
            return await _pass_step('generate_video_replicate', ctx, state)

    state['video_raw_path'] = None
    return await _pass_step(f'generate_video_{selected.replace(":", "_")}_placeholder', ctx, state)
