from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/lecture_qa"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    google_api_key: str | None = None
    llm_model: str = "gemini-3.5-flash-lite"
    llm_timeout_sec: float = 30.0
    retrieval_k: int = 5
    # If the best chunk scores below this, refuse without calling the LLM.
    # Calibrated: unrelated questions scored up to 0.60, covered ones from 0.75.
    min_score: float = 0.65


settings = Settings()
