from typing import Any


async def upscale_via_workflow(arguments: dict[str, Any]) -> dict[str, Any]:
    return {'provider': 'comfyui_upscale', 'status': 'stub', 'arguments': arguments}
