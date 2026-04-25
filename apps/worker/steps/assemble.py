from __future__ import annotations

import asyncio
import shutil
from pathlib import Path
from typing import Any

from apps.api.settings import get_settings
from apps.worker.steps._base import _pass_step


async def run_assemble(ctx: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    selected_input = (
        state.get('video_60fps_path')
        or state.get('video_upscaled_path')
        or state.get('video_raw_path')
    )
    if not selected_input:
        return await _pass_step('assemble_skipped_no_video', ctx, state)

    input_path = Path(selected_input)
    if not input_path.exists():
        return await _pass_step('assemble_skipped_missing_video', ctx, state)

    project_id = state['project_id']
    final_dir = Path(state['data_dir']) / 'projects' / str(project_id) / 'final'
    final_dir.mkdir(parents=True, exist_ok=True)
    output_path = final_dir / 'master.mp4'

    settings = get_settings()
    try:
        process = await asyncio.create_subprocess_exec(
            settings.ffmpeg_bin,
            '-y',
            '-i',
            str(input_path),
            '-c',
            'copy',
            str(output_path),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        _stdout, stderr = await process.communicate()
        if process.returncode != 0:
            raise RuntimeError((stderr or b'').decode(errors='ignore'))
    except Exception:
        shutil.copyfile(input_path, output_path)

    state['final_video_path'] = str(output_path)
    return await _pass_step('assemble', ctx, state)
