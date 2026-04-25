from dataclasses import dataclass
from typing import Protocol


class StepProvider(Protocol):
    slug: str


@dataclass
class ProviderRegistry:
    image: tuple[str, ...] = ('cloud:fal', 'cloud:replicate', 'local:comfyui')
    video: tuple[str, ...] = ('cloud:fal', 'cloud:replicate', 'local:comfyui')
    inpaint: tuple[str, ...] = ('local:comfyui',)
    upscale: tuple[str, ...] = ('local:video2x', 'local:comfyui_upscale')
    interp: tuple[str, ...] = ('local:flowframes',)
    voice: tuple[str, ...] = ('cloud:elevenlabs', 'local:piper', 'upload')
    music: tuple[str, ...] = ('cloud:fal_mmaudio', 'cloud:suno_replicate', 'upload')
    assemble: tuple[str, ...] = ('local:moviepy', 'local:ffmpeg')


registry = ProviderRegistry()
