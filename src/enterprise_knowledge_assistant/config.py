from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    llm_model: str
    ollama_base_url: str
    temperature: float

    qdrant_collection: str
    qdrant_path: Path = PROJECT_ROOT / "data" / "qdrant"

    embedding_model: str
    embedding_dim: int

    chunk_size: int
    chunk_overlap: int

    top_k: int

    data_dir: Path = PROJECT_ROOT / "data" / "raw"
    manifest_path: Path = PROJECT_ROOT / "data" / "manifest.json"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8"
    )


settings = Settings()