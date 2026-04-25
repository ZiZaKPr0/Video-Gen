from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from apps.api.settings import get_settings

router = APIRouter()
settings = get_settings()


@router.get('/{relative_path:path}')
def get_media(relative_path: str) -> FileResponse:
    target = (Path(settings.data_dir) / relative_path).resolve()
    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail='Media file not found')
    return FileResponse(target)
