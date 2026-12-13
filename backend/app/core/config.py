import os

class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "ClarityFlow API")
    API_PREFIX: str = "/api/v1"
    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", "*").split(",")

settings = Settings()
