from fastapi import APIRouter

from apps.api.routes import jobs, media, projects, providers, storyboard, tower, ws

api_router = APIRouter()
api_router.include_router(projects.router, prefix='/projects', tags=['projects'])
api_router.include_router(jobs.router, prefix='/jobs', tags=['jobs'])
api_router.include_router(storyboard.router, prefix='/storyboard', tags=['storyboard'])
api_router.include_router(providers.router, prefix='/providers', tags=['providers'])
api_router.include_router(tower.router, prefix='/tower', tags=['tower'])
api_router.include_router(media.router, prefix='/media', tags=['media'])
api_router.include_router(ws.router, tags=['ws'])
