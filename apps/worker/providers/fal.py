from typing import Any


async def submit_video(arguments: dict[str, Any]) -> dict[str, Any]:
    model = str(arguments.get('model') or 'fal-ai/veo3')
    if arguments.get('simulate') is True:
        return {'provider': 'fal', 'status': 'simulated', 'arguments': arguments}

    try:
        import fal_client
    except Exception:
        return {'provider': 'fal', 'status': 'stub', 'reason': 'fal-client not installed'}

    try:
        result = await fal_client.run_async(model, arguments=arguments)
        return {'provider': 'fal', 'status': 'ok', 'result': result}
    except Exception as exc:
        return {'provider': 'fal', 'status': 'error', 'error': str(exc)}
