from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.api.db import init_db
from apps.api.routes import api_router
from apps.api.settings import get_settings

settings = get_settings()

app = FastAPI(title='Video-Gen API', version='0.1.0')
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[item.strip() for item in settings.cors_origins.split(',') if item.strip()],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.on_event('startup')
def on_startup() -> None:
    Path(settings.data_dir).mkdir(parents=True, exist_ok=True)
    init_db()


@app.get('/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}
