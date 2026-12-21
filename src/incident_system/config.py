from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    database_url: str

    # Настройки JWT. Значение можно переопределить в файле .env.
    jwt_secret: str = "laboratory-work-2-secret-key-change-me-2026"
    jwt_expire_minutes: int = 60


settings = Settings()
