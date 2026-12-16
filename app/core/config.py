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


settings = Settings()
