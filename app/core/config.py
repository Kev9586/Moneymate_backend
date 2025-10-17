import os
from pydantic_settings import BaseSettings, SettingsConfigDict

env_file = ".env.test" if os.environ.get("APP_ENV") == "test" else ".env"

class Settings(BaseSettings):
    FIREBASE_CREDENTIALS_PATH: str
    FIREBASE_PROJECT_ID: str
    SMTP_HOST: str
    SMTP_PORT: int
    SMTP_USER: str
    SMTP_PASS: str
    APP_ENV: str = "development"

    model_config = SettingsConfigDict(env_file=env_file, extra='ignore')

settings = Settings()