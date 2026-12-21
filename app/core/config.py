from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str
    debug: bool
    api_prefix: str

    database_url: str
    test_database_url: str

    redis_url: str
    test_redis_url: str

    access_token_ttl_seconds: int
    refresh_token_ttl_seconds: int

    access_cookie_name: str
    refresh_cookie_name: str

    cookie_secure: bool

    bcrypt_rounds: int


settings = Settings()
