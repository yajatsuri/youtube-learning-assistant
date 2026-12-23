from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/lecture_qa"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    # Only used by the embedding benchmark.
    google_api_key: str | None = None


settings = Settings()
