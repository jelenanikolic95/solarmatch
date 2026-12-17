from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "SolarMatch"
    debug: bool = False
    api_prefix: str = "/api"

    database_url: str = "postgresql+psycopg://solarmatch:solarmatch@localhost:5432/solarmatch"
    test_database_url: str = (
        "postgresql+psycopg://solarmatch:solarmatch@localhost:5432/solarmatch_test"
    )

    redis_url: str = "redis://localhost:6380/0"
    test_redis_url: str = "redis://localhost:6380/15"

    access_token_ttl_seconds: int = 15 * 60
    refresh_token_ttl_seconds: int = 7 * 24 * 60 * 60

    access_cookie_name: str = "sm_access"
    refresh_cookie_name: str = "sm_refresh"

    cookie_secure: bool = True

    bcrypt_rounds: int = 12


settings = Settings()
