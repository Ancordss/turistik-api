# sportivus_api/config.py
from pydantic_settings import BaseSettings
from datetime import timedelta

class Settings(BaseSettings):
    DATABASE_URL: str
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Turistik API"

    # JWT Settings
    SECRET_KEY: str = "your-secret-key-here"  # Change this in production!
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    COOKIE_DOMAIN: str = "localhost"  # Change in production
    COOKIE_SECURE: bool = False  # Set to True in production (HTTPS)

    # CORS Settings
    CORS_ORIGINS: list = [
        "http://localhost:5173",
        "http://localhost:3001",
        "http://localhost:3000",
        "http://localhost:3002",
        # Add your production domain here
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()