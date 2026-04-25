from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from apps.api.settings import get_settings
from apps.worker.providers.video2x import upscale as video2x_upscale
from apps.worker.steps._base import _pass_step

async def run_upscale(ctx: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    provider_config = state.get('provider_config', {})
    selected = provider_config.get('upscale', 'local:video2x')
    if selected != 'local:video2x':
        return await _pass_step('upscale_skipped_non_video2x', ctx, state)

    input_video = (
        state.get('video_raw_path')
        or state.get('video_path')
        or state.get('input_video_path')
    )
    if not input_video:
        return await _pass_step('upscale_skipped_no_input', ctx, state)

    input_path = Path(input_video)
    if not input_path.exists():
        raise FileNotFoundError(f'Upscale input not found: {input_path}')

    settings = get_settings()
    project_id = state['project_id']
    out_dir = Path(state['data_dir']) / 'projects' / str(project_id) / 'shots' / '01'
    out_dir.mkdir(parents=True, exist_ok=True)
    output_path = out_dir / 'clip_up.mp4'

    # Fire provider call so we keep one place for future enhancements.
    video2x_upscale({'input': str(input_path), 'output': str(output_path)})

    try:
        process = await asyncio.create_subprocess_exec(
            settings.video2x_bin,
            '-i',
            str(input_path),
            '-o',
            str(output_path),
            '-p',
            'realesrgan',
            '-s',
            '2',
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        _stdout, stderr = await process.communicate()
        if process.returncode != 0:
            raise RuntimeError(f'Video2X failed: {(stderr or b"").decode(errors="ignore")[-400:]}')
    except FileNotFoundError:
        output_path.write_bytes(input_path.read_bytes())
        state['video_upscaled_path'] = str(output_path)
        return await _pass_step('upscale_passthrough_video2x_missing', ctx, state)

    state['video_upscaled_path'] = str(output_path)
    return await _pass_step('upscale', ctx, state)
