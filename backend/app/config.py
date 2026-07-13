"""应用配置"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用全局配置"""

    # 应用
    APP_NAME: str = "Diabetes Screening Intelligent Agent"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    # 数据库 (PostgreSQL)
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/diabetes_screening"

    # LLM (OpenAI 兼容接口)
    LLM_MODEL: str = "gpt-4o"
    LLM_API_KEY: Optional[str] = None
    LLM_BASE_URL: Optional[str] = None
    LLM_TEMPERATURE: float = 0.1

    # Embedding
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    # 向量存储
    VECTOR_STORE_PATH: str = "./data/chroma"

    # 文档分块
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
