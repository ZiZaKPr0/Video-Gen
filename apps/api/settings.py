from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    api_host: str = Field(default='0.0.0.0', alias='API_HOST')
    api_port: int = Field(default=8000, alias='API_PORT')
    cors_origins: str = Field(default='http://localhost:3000', alias='CORS_ORIGINS')

    redis_url: str = Field(default='redis://127.0.0.1:6379/0', alias='REDIS_URL')
    data_dir: str = Field(default='./data', alias='DATA_DIR')
    db_path: str = Field(default='./data/jobs.db', alias='DB_PATH')

    comfyui_url: str = Field(default='http://127.0.0.1:8188', alias='COMFYUI_URL')
    flowframes_cli: str = Field(default='FlowframesCmd.exe', alias='FLOWFRAMES_CLI')
    video2x_bin: str = Field(default='video2x', alias='VIDEO2X_BIN')
    ffmpeg_bin: str = Field(default='ffmpeg', alias='FFMPEG_BIN')

    power_on_driver: str = Field(default='manual', alias='POWER_ON_DRIVER')
    tower_host: str = Field(default='tower', alias='TOWER_HOST')
    allow_tower_sleep: bool = Field(default=True, alias='ALLOW_TOWER_SLEEP')


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
