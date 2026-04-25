import ctypes
import subprocess
from datetime import timedelta

from fastapi import APIRouter, HTTPException

from apps.api.models import TowerStatus
from apps.api.settings import get_settings

router = APIRouter()
settings = get_settings()


def _gpu_busy() -> bool:
    try:
        completed = subprocess.run(
            ['nvidia-smi', '--query-gpu=utilization.gpu', '--format=csv,noheader,nounits'],
            capture_output=True,
            text=True,
            check=False,
        )
        if completed.returncode != 0:
            return False
        values = [line.strip() for line in completed.stdout.splitlines() if line.strip()]
        return any(int(item) > 5 for item in values)
    except Exception:
        return False


def _uptime_str() -> str:
    # Windows uptime from system tick count.
    milliseconds = ctypes.windll.kernel32.GetTickCount64()
    return str(timedelta(milliseconds=milliseconds))


@router.get('/status', response_model=TowerStatus)
def tower_status() -> TowerStatus:
    return TowerStatus(online=True, uptime=_uptime_str(), gpu_busy=_gpu_busy())


@router.post('/sleep')
def tower_sleep() -> dict[str, str]:
    if not settings.allow_tower_sleep:
        raise HTTPException(status_code=403, detail='Tower sleep disabled by configuration')

    completed = subprocess.run(
        ['shutdown', '/s', '/t', '30', '/c', 'Apagado solicitado desde dashboard Video-Gen'],
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        raise HTTPException(status_code=500, detail=completed.stderr or 'Failed to schedule shutdown')

    return {'status': 'accepted', 'message': 'Sleep command scheduled in 30 seconds'}
