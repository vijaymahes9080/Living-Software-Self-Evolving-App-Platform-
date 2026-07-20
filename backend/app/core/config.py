import os
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    PROJECT_NAME: str = "Living Software Platform"
    API_V1_STR: str = "/api/v1"
    
    # Databases
    DATABASE_URL: str = Field(default="sqlite:///./living_software.db")
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    
    # Vector DB
    QDRANT_HOST: str = Field(default="localhost")
    QDRANT_PORT: int = Field(default=6333)
    QDRANT_COLLECTION: str = "repository_code_vectors"
    
    # LLM Settings
    # Supports "openrouter", "huggingface", "local" (llama.cpp / custom server)
    LLM_API_PROVIDER: str = Field(default="huggingface") 
    LLM_API_KEY: str = Field(default="")
    LLM_MODEL: str = Field(default="Qwen/Qwen2.5-Coder-7B-Instruct")
    LOCAL_MODEL_ENDPOINT: str = Field(default="http://localhost:8000/v1")
    
    # Security
    SECRET_KEY: str = Field(default="9e048a1c8f185ef35e98218be60db61bcf773db8faad84df94df58a43fe8df1b")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
