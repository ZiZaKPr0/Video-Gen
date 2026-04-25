from fastapi import APIRouter, HTTPException

from apps.api.models import StoryboardRequest, StoryboardResponse, StoryboardShot

router = APIRouter()


@router.post('/generate', response_model=StoryboardResponse)
def generate_storyboard(payload: StoryboardRequest) -> StoryboardResponse:
    if payload.n_shots <= 0:
        raise HTTPException(status_code=400, detail='n_shots must be > 0')

    shot_duration = max(1, payload.duration // payload.n_shots)
    shots = [
        StoryboardShot(
            order=index + 1,
            image_prompt=f"{payload.brief}. cinematic frame {index + 1}",
            video_prompt=f"{payload.brief}. camera motion shot {index + 1}",
            duration=shot_duration,
        )
        for index in range(payload.n_shots)
    ]
    return StoryboardResponse(shots=shots)
