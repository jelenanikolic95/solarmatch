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

    # Sessions live in Redis. Tests use a separate Redis database (15) and empty it.
    redis_url: str = "redis://localhost:6380/0"
    test_redis_url: str = "redis://localhost:6380/15"

    # Access token: short-lived, sent with every API call.
    # Refresh token: gets a new pair; each use moves the 7-day window forward.
    access_token_ttl_seconds: int = 15 * 60
    refresh_token_ttl_seconds: int = 7 * 24 * 60 * 60

    # Names of the session cookies
    access_cookie_name: str = "sm_access"
    refresh_cookie_name: str = "sm_refresh"

    # Cookies are sent only over HTTPS when true. Set false for plain http://localhost.
    cookie_secure: bool = True

    # bcrypt work factor: each +1 doubles the time to hash (and to guess) a password.
    bcrypt_rounds: int = 12


settings = Settings()
