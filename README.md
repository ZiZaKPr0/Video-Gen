# Video-Gen

Orquestador local/cloud para creación de vídeos con pipeline configurable por paso.

## Stack
- API: FastAPI + Arq + SQLite + Redis
- Worker: Python async (providers cloud/local)
- Web: Next.js (App Router)
- Pipeline local: ComfyUI, Video2X, Flowframes, MoviePy/FFmpeg

## Requisitos
- Python 3.12+
- Node 20+
- Docker Desktop (Redis)
- Torre Windows con NVIDIA + herramientas locales instaladas

## Arranque rápido (desarrollo)
1. `copy .env.example .env`
2. `uv sync`
3. `docker compose up -d redis`
4. API: `uv run uvicorn apps.api.main:app --host 0.0.0.0 --port 8000`
5. Worker: `uv run arq apps.worker.main.WorkerSettings`
6. Web:
   - `cd apps/web`
   - `npm install`
   - `npm run dev -- -H 0.0.0.0 -p 3000`

## Endpoints base
- `GET /health`
- `GET /providers`
- `GET /tower/status`
- `POST /tower/sleep`
- `WS /ws/jobs/{job_id}`

## Estado
Scaffold inicial creado. Los steps de pipeline están preparados como esqueletos para conectar providers reales.
