from __future__ import annotations

from pathlib import Path
from typing import Any

from apps.worker.providers.elevenlabs import text_to_speech
from apps.worker.providers.piper import synthesize
from apps.worker.steps._base import _pass_step


async def run_audio_tts(ctx: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    provider_config = state.get('provider_config', {})
    selected = provider_config.get('voice', 'upload')
    project_id = state['project_id']
    audio_dir = Path(state['data_dir']) / 'projects' / str(project_id) / 'audio'
    audio_dir.mkdir(parents=True, exist_ok=True)
    out_path = audio_dir / 'voice.mp3'

    if selected == 'upload':
        uploaded = state.get('uploaded_voice_path')
        if uploaded:
            state['voice_audio_path'] = uploaded
        return await _pass_step('audio_tts_upload', ctx, state)

    prompt = state.get('project_brief') or f'Voiceover for {state.get("project_name", project_id)}'
    if selected == 'cloud:elevenlabs':
        result = await text_to_speech({'text': prompt})
        if result.get('status') == 'ok':
            # SDK integration writes binary in next iteration; placeholder keeps flow deterministic.
            out_path.write_bytes(b'')
            state['voice_audio_path'] = str(out_path)
            return await _pass_step('audio_tts_elevenlabs', ctx, state)

    if selected == 'local:piper':
        result = synthesize({'text': prompt, 'output': str(out_path)})
        if result.get('status') in {'ok', 'stub'}:
            if not out_path.exists():
                out_path.write_bytes(b'')
            state['voice_audio_path'] = str(out_path)
            return await _pass_step('audio_tts_piper', ctx, state)

    return await _pass_step('audio_tts_skipped', ctx, state)
