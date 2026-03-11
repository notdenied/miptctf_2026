from pydantic_settings import BaseSettings
from pydantic import Field
from datetime import datetime
from typing import List


class Settings(BaseSettings):
    bot_token: str
    tasks_dir: str = "/app/tasks"
    cache_ttl_seconds: int = 100
    start_datetime: datetime
    admins: List[int] = Field(default_factory=list)

    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'


settings = Settings()  # type: ignore
