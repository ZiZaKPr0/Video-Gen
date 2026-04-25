from __future__ import annotations

from pathlib import Path
from typing import Any

from apps.worker.providers.comfyui import run_workflow
from apps.worker.steps._base import _pass_step
from apps.worker.workflow_utils import load_workflow, render_workflow


async def run_generate_image(ctx: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    provider_config = state.get('provider_config', {})
    selected = provider_config.get('image', 'local:comfyui')
    project_id = state['project_id']
    project_root = Path(state['data_dir']) / 'projects' / str(project_id)
    shot_dir = project_root / 'shots' / '01'
    shot_dir.mkdir(parents=True, exist_ok=True)

    if selected == 'local:comfyui':
        workflow_path = Path('workflows') / 'sdxl_image.json'
        workflow = load_workflow(workflow_path)
        if workflow:
            rendered = render_workflow(
                workflow,
                {
                    'prompt': state.get('project_brief') or f'Project {state.get("project_name", project_id)}',
                },
            )
            result = await run_workflow(
                {
                    'workflow': rendered,
                    'output_dir': str(shot_dir),
                    'monitor_progress': True,
                }
            )
            files = result.get('downloaded_files', [])
            if files:
                state['image_path'] = files[0]
                return await _pass_step('generate_image_comfy', ctx, state)

    state['image_path'] = None
    return await _pass_step(f'generate_image_{selected.replace(":", "_")}', ctx, state)
