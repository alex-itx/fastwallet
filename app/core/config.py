from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Конфигурация приложения и БД.
    """
    APP_DEBUG: bool = True

    # БД
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "fastwallet"
    POSTGRES_USER: str = "fastwallet"
    POSTGRES_PASSWORD: str = "fastwallet"

    # JWT: секрет и срок жизни токена (в минутах)
    JWT_SECRET_KEY: str = "change_me"       # в проде задаётся через переменные окружения
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(env_prefix="FASTWALLET_", env_file=".env")

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

settings = Settings()
