from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # por seguridad: ignora variables extra si aparecen
    )

    APP_ENV: str = "dev"
    APP_NAME: str = "SecureTasks"
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str | None = None

    # ✅ JWT (lo que ya tienes en tu .env)
    JWT_SECRET: str
    JWT_ALG: str = "HS256"
    JWT_ISSUER: str = "securetasks"
    JWT_AUDIENCE: str = "securetasks-web"
    JWT_EXPIRE_MIN: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 14
settings = Settings()
