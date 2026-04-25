from __future__ import annotations

from pathlib import Path
from typing import Any

from apps.worker.providers.fal import submit_video
from apps.worker.providers.replicate import run_model
from apps.worker.steps._base import _pass_step


async def run_audio_music(ctx: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    provider_config = state.get('provider_config', {})
    selected = provider_config.get('music', 'upload')
    project_id = state['project_id']
    audio_dir = Path(state['data_dir']) / 'projects' / str(project_id) / 'audio'
    audio_dir.mkdir(parents=True, exist_ok=True)
    out_path = audio_dir / 'music.mp3'

    if selected == 'upload':
        uploaded = state.get('uploaded_music_path')
        if uploaded:
            state['music_audio_path'] = uploaded
        return await _pass_step('audio_music_upload', ctx, state)

    prompt = state.get('project_brief') or f'Background music for {state.get("project_name", project_id)}'
    if selected == 'cloud:fal_mmaudio':
        result = await submit_video({'prompt': prompt, 'duration': 30})
        if result.get('status') in {'ok', 'simulated'}:
            out_path.write_bytes(b'')
            state['music_audio_path'] = str(out_path)
            return await _pass_step('audio_music_fal', ctx, state)

    if selected == 'cloud:suno_replicate':
        result = await run_model({'model': 'suno-ai/bark', 'prompt': prompt})
        if result.get('status') in {'ok', 'stub'}:
            out_path.write_bytes(b'')
            state['music_audio_path'] = str(out_path)
            return await _pass_step('audio_music_replicate', ctx, state)

    return await _pass_step('audio_music_skipped', ctx, state)
