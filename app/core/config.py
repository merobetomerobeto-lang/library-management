from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Library Management System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    SECRET_KEY: str = "changeme-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    DATABASE_URL: str = "postgresql://user:password@localhost:5432/library_db"

    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_TTL: int = 300  # seconds

    MAX_BORROW_LIMIT: int = 5

    class Config:
        env_file = ".env"


settings = Settings()
