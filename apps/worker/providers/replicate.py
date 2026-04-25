from typing import Any


async def run_model(arguments: dict[str, Any]) -> dict[str, Any]:
    model = str(arguments.pop('model', 'kwaivgi/kling-v2.1'))

    try:
        import replicate
    except Exception:
        return {'provider': 'replicate', 'status': 'stub', 'reason': 'replicate not installed'}

    try:
        output = replicate.run(model, input=arguments)
        return {'provider': 'replicate', 'status': 'ok', 'output': output}
    except Exception as exc:
        return {'provider': 'replicate', 'status': 'error', 'error': str(exc)}
