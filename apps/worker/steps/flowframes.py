from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from apps.api.settings import get_settings
from apps.worker.steps._base import _pass_step

async def run_flowframes(ctx: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    input_video = state.get('video_upscaled_path') or state.get('video_raw_path')
    if not input_video:
        return await _pass_step('flowframes_skipped_no_input', ctx, state)

    input_path = Path(input_video)
    if not input_path.exists():
        raise FileNotFoundError(f'Flowframes input not found: {input_path}')

    settings = get_settings()
    project_id = state['project_id']
    out_dir = Path(state['data_dir']) / 'projects' / str(project_id) / 'shots' / '01' / 'interp'
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        process = await asyncio.create_subprocess_exec(
            settings.flowframes_cli,
            str(input_path),
            '-output',
            str(out_dir),
            '-ai',
            'RifeCuda',
            '-model',
            'rife-v4.6',
            '-factor',
            '2',
            '-output-mode',
            'MP4',
            '-start',
            '-quit-when-done',
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        _stdout, stderr = await process.communicate()
        if process.returncode != 0:
            raise RuntimeError(f'Flowframes failed: {(stderr or b"").decode(errors="ignore")[-400:]}')
    except FileNotFoundError:
        passthrough = out_dir / input_path.name
        passthrough.write_bytes(input_path.read_bytes())
        state['video_60fps_path'] = str(passthrough)
        return await _pass_step('flowframes_passthrough_missing_cli', ctx, state)

    candidates = sorted(out_dir.glob('*.mp4'), key=lambda path: path.stat().st_mtime, reverse=True)
    if not candidates:
        raise RuntimeError('Flowframes finished but no MP4 output was found')

    state['video_60fps_path'] = str(candidates[0])
    return await _pass_step('flowframes', ctx, state)
