from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from uuid import uuid4

import httpx
import websockets

from apps.api.settings import get_settings

async def run_workflow(arguments: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    base_url = str(arguments.get('comfyui_url') or settings.comfyui_url).rstrip('/')
    workflow = arguments.get('workflow')
    if not isinstance(workflow, dict) or not workflow:
        raise ValueError("ComfyUI workflow must be a non-empty dict in 'workflow'")

    client_id = str(arguments.get('client_id') or uuid4())
    payload = {'prompt': workflow, 'client_id': client_id}

    async with httpx.AsyncClient(timeout=120) as client:
        prompt_response = await client.post(f'{base_url}/prompt', json=payload)
        prompt_response.raise_for_status()
        prompt_data = prompt_response.json()
        prompt_id = prompt_data['prompt_id']

        monitor_progress = bool(arguments.get('monitor_progress', True))
        progress_events: list[dict[str, Any]] = []
        if monitor_progress:
            ws_url = base_url.replace('http://', 'ws://').replace('https://', 'wss://')
            ws_url = f'{ws_url}/ws?{urlencode({"clientId": client_id})}'
            async with websockets.connect(ws_url, open_timeout=10, close_timeout=5) as ws:
                while True:
                    raw = await ws.recv()
                    message = json.loads(raw)
                    msg_type = message.get('type')
                    data = message.get('data') or {}
                    if data.get('prompt_id') and data.get('prompt_id') != prompt_id:
                        continue
                    progress_events.append(message)
                    if msg_type == 'executing' and data.get('node') is None:
                        break

        history_response = await client.get(f'{base_url}/history/{prompt_id}')
        history_response.raise_for_status()
        history_data = history_response.json()
        outputs = history_data.get(prompt_id, {}).get('outputs', {})

        downloaded: list[str] = []
        output_dir_raw = arguments.get('output_dir')
        if output_dir_raw:
            output_dir = Path(output_dir_raw)
            output_dir.mkdir(parents=True, exist_ok=True)
            for node_output in outputs.values():
                for image in node_output.get('images', []):
                    query = urlencode(
                        {
                            'filename': image['filename'],
                            'subfolder': image.get('subfolder', ''),
                            'type': image.get('type', 'output'),
                        }
                    )
                    view_response = await client.get(f'{base_url}/view?{query}')
                    view_response.raise_for_status()
                    destination = output_dir / image['filename']
                    destination.write_bytes(view_response.content)
                    downloaded.append(str(destination))

    return {
        'provider': 'comfyui',
        'status': 'ok',
        'prompt_id': prompt_id,
        'progress_events': progress_events,
        'outputs': outputs,
        'downloaded_files': downloaded,
    }
