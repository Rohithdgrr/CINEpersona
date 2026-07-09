from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    tmdb_api_key: str
    tmdb_base_url: str = "https://api.themoviedb.org/3"
    frontend_origin: str = "http://localhost:5173"

    llm_provider: str = "openrouter"
    openrouter_api_key: str = ""
    openrouter_model: str = "openai/gpt-4o-mini"
    nvidia_api_key: str = ""
    nvidia_model: str = "meta/llama-3.1-8b-instruct"

    embedding_model: str = "BAAI/bge-small-en-v1.5"
    qdrant_path: str = "./qdrant_storage"

    confidence_threshold: float = 0.70
    db_pool_size: int = 5
    db_max_overflow: int = 10

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
