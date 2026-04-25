from typing import Any


def assemble(arguments: dict[str, Any]) -> dict[str, Any]:
    # TODO: use ffmpeg concat and amix.
    return {'provider': 'ffmpeg', 'status': 'stub', 'arguments': arguments}
