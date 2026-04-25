from fastapi import APIRouter

router = APIRouter()


@router.get('')
def get_providers() -> dict[str, list[str]]:
    return {
        'image': ['cloud:fal', 'cloud:replicate', 'local:comfyui'],
        'video': ['cloud:fal', 'cloud:replicate', 'local:comfyui'],
        'inpaint': ['local:comfyui'],
        'upscale': ['local:video2x', 'local:comfyui_upscale'],
        'interp': ['local:flowframes'],
        'voice': ['cloud:elevenlabs', 'local:piper', 'upload'],
        'music': ['cloud:fal_mmaudio', 'cloud:suno_replicate', 'upload'],
        'assemble': ['local:moviepy', 'local:ffmpeg'],
    }
