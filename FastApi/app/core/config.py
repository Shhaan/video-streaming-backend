from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings): 
    APP_NAME: str = "FastAPI Project"
    DEBUG: bool 
    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int 
    API_V1_STR: str = "/api/v1"
 
    SECRET_KEY: str  
    ALGORITHM: str 
   
    ACCESS_TOKEN_EXPIRE_MINUTES: int  
    REFRESH_TOKEN_EXPIRE_DAYS: int  
    RABIT_MQ_URL:str
    BACKEND_CORS_ORIGINS: List[str]  
    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:"
            f"{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:"
            f"{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
