"""Application configuration.

Settings are read from environment variables, falling back to a local ``.env`` file.
The ``.env`` file is gitignored and must never contain real values in source control.

AWS analog: in a deployed environment these values come from AWS Secrets Manager or SSM
Parameter Store and are injected as environment variables at runtime. The variable names
stay identical; only the source of the value changes, so no application code changes when
moving from local to cloud.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed, validated application settings loaded once at startup."""

    # SQLAlchemy connection string. AWS analog: points at an RDS endpoint instead of localhost.
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/career_pipeline"

    # USAJOBS API credentials. Both are required to call the API; see .env.example.
    usajobs_api_key: str = ""
    usajobs_user_agent: str = ""

    # Free-form environment label used in logs and the health check.
    app_env: str = "local"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        # Ignore unrelated environment variables so the app does not fail to boot.
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance.

    Caching means the ``.env`` file is parsed once per process. Tests can clear the cache
    via ``get_settings.cache_clear()`` when they need to override configuration.
    """

    return Settings()
